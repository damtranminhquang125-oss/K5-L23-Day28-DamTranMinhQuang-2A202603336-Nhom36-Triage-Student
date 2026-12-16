#!/usr/bin/env python3
"""Cổng kiểm tra QA tự động trước khi đóng job CVAT (Phần nâng cao · Day 28 · NHOM36).

Chạy hoàn toàn độc lập với dự đoán mô hình (chỉ dùng labels.csv, support.csv,
ego.json và bev_points.json/js) để phát hiện sớm lỗi nhãn và lỗi đồng bộ trước
khi khóa job, đồng thời tách vùng mù sector LiDAR (SNS) nhằm tránh xóa nhầm hộp.

Mặc định chỉ in bảng số liệu tổng hợp (không in tọa độ từng hộp hay ảnh) để
an toàn khi trình chiếu và tuân thủ quy định bảo mật dữ liệu. Dùng cờ --details
khi kiểm tra cục bộ từng track/frame trong buổi demo trực tiếp.
"""
from __future__ import annotations

import argparse
import base64
import collections
import csv
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

# Cho phép chạy trực tiếp từ gốc repo: python src/tinh-nang/cvat_preclose_qa.py
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from evalkit.core import SEQS, _track_rows, corners, find_pack, iou_bev, load_seq, wrap

# Khoảng chiều dài chuẩn (m) tham khảo theo class cuboid 1–5 (có thể chỉnh bằng tham số)
CLASS_LEN_RANGE = {
    1: (2.8, 5.5),   # Ô tô con
    2: (4.6, 9.0),   # Xe tải nhẹ / Van
    3: (8.5, 16.0),  # Xe buýt / Tải lớn
    4: (1.0, 3.0),   # Xe máy / Xe đạp
    5: (0.25, 1.5),  # Người đi bộ
}

CLASS_NAMES = {
    1: "Ô tô con",
    2: "Van/Tải nhẹ",
    3: "Buýt/Tải lớn",
    4: "Xe 2 bánh",
    5: "Người đi bộ",
}


def load_bev_frames(seq_name: str, pack_dir: Path) -> list[np.ndarray]:
    """Đọc điểm LiDAR BEV (N×2 float32, mét) từ bev_points.json hoặc bev_points.js."""
    seq_dir = pack_dir / seq_name
    jsn = seq_dir / "bev_points.json"
    if jsn.is_file():
        data = json.loads(jsn.read_text(encoding="utf-8"))
    else:
        js = seq_dir / "bev_points.js"
        text = js.read_text(encoding="utf-8")
        marker = f'window.D28_PTS["{seq_name}"] = '
        _, found, body = text.partition(marker)
        if not found:
            raise ValueError(f"Không đọc được {js.name} của {seq_name}")
        data = json.loads(body.rstrip()[:-1])
    scale = float(data["scale_m"])
    dtype_str = str(data.get("dtype", "int16")).lower()
    dtype = np.dtype("<i2") if "int16" in dtype_str else np.dtype(dtype_str)
    frames = []
    for raw in data["frames"]:
        if isinstance(raw, str):
            arr = np.frombuffer(base64.b64decode(raw), dtype=dtype)
            pts = (arr.reshape(-1, 2).astype(np.float32)) * scale if arr.size else np.empty((0, 2), np.float32)
        else:
            pts = np.asarray(raw, dtype=np.float32).reshape(-1, 2)
        frames.append(pts)
    return frames


def count_points_in_box(pts: np.ndarray, box: np.ndarray, pad: float = 0.0) -> int:
    """Đếm số điểm BEV nằm trong hộp xoay (mở rộng mỗi phía thêm pad mét)."""
    if len(pts) == 0:
        return 0
    x, y, _, l, w, _, yaw = box
    hl = l / 2.0 + pad
    hw = w / 2.0 + pad
    dx = pts[:, 0] - x
    dy = pts[:, 1] - y
    r = math.hypot(hl, hw)
    near = (np.abs(dx) <= r) & (np.abs(dy) <= r)
    if not np.any(near):
        return 0
    dx, dy = dx[near], dy[near]
    c, s = math.cos(-yaw), math.sin(-yaw)
    lx = c * dx - s * dy
    ly = s * dx + c * dy
    return int(np.sum((np.abs(lx) <= hl) & (np.abs(ly) <= hw)))


def detect_blind_sectors(
    bev_frames: list[np.ndarray],
    n_sectors: int = 36,
    min_median: float = 30.0,
    ratio_thr: float = 0.12,
    abs_thr: int = 6,
    min_run: int = 3,
) -> tuple[np.ndarray, list[dict]]:
    """Phát hiện ma trận (n_frames, n_sectors) vùng mất góc quét LiDAR kéo dài."""
    nf = len(bev_frames)
    counts = np.zeros((nf, n_sectors), dtype=np.int32)
    step = 2.0 * math.pi / n_sectors
    for f, pts in enumerate(bev_frames):
        if len(pts) == 0:
            continue
        ang = np.mod(np.arctan2(pts[:, 1], pts[:, 0]), 2.0 * math.pi)
        idx = np.clip((ang / step).astype(np.int32), 0, n_sectors - 1)
        counts[f] = np.bincount(idx, minlength=n_sectors)

    med = np.median(counts, axis=0)
    raw_low = np.zeros((nf, n_sectors), dtype=bool)
    for sec in range(n_sectors):
        if med[sec] >= min_median:
            thr = max(abs_thr, int(math.floor(med[sec] * ratio_thr)))
            raw_low[:, sec] = counts[:, sec] <= thr

    # Chỉ giữ các dải thiếu điểm kéo dài >= min_run frame liên tiếp để loại nhiễu đơn lẻ
    blind = np.zeros_like(raw_low)
    events = []
    for sec in range(n_sectors):
        start = None
        for f in range(nf + 1):
            is_low = bool(raw_low[f, sec]) if f < nf else False
            if is_low and start is None:
                start = f
            elif not is_low and start is not None:
                if f - start >= min_run:
                    blind[start:f, sec] = True
                    events.append({
                        "sector": sec,
                        "deg0": round(sec * 360.0 / n_sectors, 1),
                        "deg1": round((sec + 1) * 360.0 / n_sectors, 1),
                        "f0": start,
                        "f1": f - 1,
                        "min_pts": int(counts[start:f, sec].min()),
                        "med_pts": round(float(med[sec]), 1),
                    })
                start = None
    return blind, events


def _box_azimuth_span(box: np.ndarray) -> tuple[float, float, float, float]:
    """Trả về (góc tâm, độ lệch góc min, độ lệch góc max, khoảng cách tâm m) của 4 góc hộp BEV."""
    x, y = float(box[0]), float(box[1])
    dist = math.hypot(x, y)
    center = math.atan2(y, x)
    if dist < 1e-3:
        return center, -math.pi, math.pi, dist
    cs = corners(box)
    rel = [((math.atan2(float(py), float(px)) - center + math.pi) % (2.0 * math.pi)) - math.pi for px, py in cs]
    return center, min(rel), max(rel), dist


def check_gap_sync(
    seq: dict,
    bev_frames: list[np.ndarray],
    window: int = 9,
    min_pts_hit: int = 1,
    min_boxes: int = 20,
    gain_thr: float = 0.20,
) -> tuple[list[dict], set[int]]:
    """Kiểm tra lệch frame nhãn sau mỗi khoảng đứt ego=null bằng mật độ điểm LiDAR BEV."""
    L = seq["labels"]
    nf = seq["n_frames"]
    by_f = collections.defaultdict(list)
    for i in range(len(L["id"])):
        by_f[int(L["frame"][i])].append(i)

    findings = []
    shifted_frames: set[int] = set()
    for g in seq["gaps"]:
        best_cand = None
        for offset in (0, 1):
            f_start = g + offset
            f_end = min(nf, f_start + window)
            stats = {}
            for shift in (-1, 0, 1):
                hits = total = 0
                for f in range(f_start, f_end):
                    fl = f + shift
                    if not (0 <= fl < nf):
                        continue
                    pts = bev_frames[fl]
                    for i in by_f[f]:
                        total += 1
                        if count_points_in_box(pts, L["box"][i], pad=0.1) >= min_pts_hit:
                            hits += 1
                stats[shift] = (hits, total, hits / total if total else 0.0)
            h0, t0, r0 = stats[0]
            if t0 < min_boxes:
                continue
            best_shift = max((-1, 1), key=lambda s: stats[s][2])
            hb, tb, rb = stats[best_shift]
            gain = rb - r0
            if gain >= gain_thr and (best_cand is None or gain > best_cand[0]):
                best_cand = (gain, f_start, f_end, best_shift, (h0, t0, r0), (hb, tb, rb))
        if best_cand is not None:
            gain, f_start, f_end, best_shift, (h0, t0, r0), (hb, tb, rb) = best_cand
            for f in range(f_start, f_end):
                shifted_frames.add(f)
            findings.append({
                "seq": seq["name"],
                "gap": g,
                "window": f"f{f_start}-f{f_end - 1}",
                "best_shift": best_shift,
                "hit_d0": f"{h0}/{t0} ({r0 * 100:.1f}%)",
                "hit_best": f"{hb}/{tb} ({rb * 100:.1f}%)",
                "gain_pp": round(gain * 100.0, 1),
            })
    return findings, shifted_frames


def check_duplicates(seq: dict, iou_thr: float = 0.5) -> list[dict]:
    """Tìm cặp hộp nhãn trùng nhau (BEV IoU > iou_thr) trong cùng frame."""
    L = seq["labels"]
    by_f = collections.defaultdict(list)
    for i in range(len(L["id"])):
        by_f[int(L["frame"][i])].append(i)

    dups = []
    for f, idxs in sorted(by_f.items()):
        if len(idxs) < 2:
            continue
        for a_pos in range(len(idxs)):
            ia = idxs[a_pos]
            for b_pos in range(a_pos + 1, len(idxs)):
                ib = idxs[b_pos]
                val = iou_bev(L["box"][ia], L["box"][ib])
                if val > iou_thr:
                    ta, tb = int(L["id"][ia]), int(L["id"][ib])
                    dups.append({
                        "seq": seq["name"],
                        "frame": f,
                        "tracks": (min(ta, tb), max(ta, tb)),
                        "iou": round(float(val), 3),
                    })
    return dups


def check_empty_boxes(
    seq: dict,
    bev_frames: list[np.ndarray],
    blind: np.ndarray,
    shifted_frames: set[int] | None = None,
    max_ghost_dist: float = 40.0,
    pad_m: float = 0.5,
    max_pad_pts: int = 1,
) -> dict:
    """Phân loại hộp nhãn 0 điểm LiDAR thành lệch frame (PRC), vùng mù (SNS), nghi ma (LBL) và bị che/xa."""
    L = seq["labels"]
    sup = seq["support"]
    shifted = shifted_frames or set()
    n_sectors = blind.shape[1]
    step = 2.0 * math.pi / n_sectors

    by_f = collections.defaultdict(list)
    for i in range(len(L["id"])):
        by_f[int(L["frame"][i])].append(i)

    track_lens = collections.Counter(int(t) for t in L["id"])
    track_max_pts = collections.Counter()
    for i in range(len(L["id"])):
        tid = int(L["id"][i])
        f = int(L["frame"][i])
        np_i = sup.get(("label", f, tid), (0, 0.0))[0]
        if np_i > track_max_pts[tid]:
            track_max_pts[tid] = np_i

    res = {
        "shifted_gap_prc": [],
        "blind_sector_sns": [],
        "suspected_ghost_lbl": [],
        "occluded_or_far": [],
    }

    for f, idxs in sorted(by_f.items()):
        # Danh sách vật cản có đủ điểm LiDAR để kiểm tra che khuất tia nhìn từ ego
        occluders = []
        for i in idxs:
            tid = int(L["id"][i])
            n_pts, _ = sup.get(("label", f, tid), (0, 0.0))
            if n_pts >= 5:
                occluders.append((i, *_box_azimuth_span(L["box"][i])))

        pts = bev_frames[f]
        for i in idxs:
            tid = int(L["id"][i])
            n_pts, dist = sup.get(("label", f, tid), (0, 0.0))
            if n_pts != 0:
                continue
            box = L["box"][i]
            ang = math.atan2(float(box[1]), float(box[0])) % (2.0 * math.pi)
            sec = min(n_sectors - 1, int(ang / step))
            rec = {
                "seq": seq["name"],
                "frame": f,
                "track": tid,
                "dist": round(float(dist), 1),
                "track_len": int(track_lens[tid]),
                "all_zero_track": track_max_pts[tid] == 0,
            }
            if f in shifted:
                res["shifted_gap_prc"].append(rec)
                continue
            if blind[f, sec]:
                res["blind_sector_sns"].append(rec)
                continue

            if dist > max_ghost_dist:
                res["occluded_or_far"].append(rec)
                continue

            pad_pts = count_points_in_box(pts, box, pad=pad_m)
            rec["pad_pts"] = pad_pts
            if pad_pts > max_pad_pts:
                res["occluded_or_far"].append(rec)
                continue

            c_ang = math.atan2(float(box[1]), float(box[0]))
            occluded = False
            for oi, o_ang, o_lo, o_hi, o_dist in occluders:
                if oi == i or o_dist >= dist - 0.5:
                    continue
                diff = float(wrap(c_ang - o_ang))
                if o_lo <= diff <= o_hi:
                    occluded = True
                    break
            rec["az_occluded"] = occluded
            # Giữ nguyên tắc: track rỗng toàn bộ (mọi frame = 0 điểm) ngoài vùng mù/gap
            # vẫn đưa vào hàng nghi ma để người kiểm xác nhận (kèm cờ az_occluded nếu bị che 2D)
            if not occluded or rec["all_zero_track"]:
                res["suspected_ghost_lbl"].append(rec)
            else:
                res["occluded_or_far"].append(rec)
    return res


def check_class_consistency(seq: dict, min_track_frames: int = 3) -> tuple[list[dict], list[dict]]:
    """Phát hiện track nhảy class giữa chừng và track lệch chiều dài so với class."""
    L = seq["labels"]
    jumps = []
    size_mismatch = []
    for tid, rows in _track_rows(L).items():
        classes = [int(L["cls"][r]) for r in rows]
        uniq = sorted(set(classes))
        if len(uniq) > 1:
            jumps.append({
                "seq": seq["name"],
                "track": tid,
                "n_frames": len(rows),
                "classes": uniq,
            })
            continue
        cls = uniq[0]
        if len(rows) < min_track_frames or cls not in CLASS_LEN_RANGE:
            continue
        med_l = float(np.median(L["box"][rows, 3]))
        lo, hi = CLASS_LEN_RANGE[cls]
        if med_l < lo or med_l > hi:
            size_mismatch.append({
                "seq": seq["name"],
                "track": tid,
                "n_frames": len(rows),
                "cls": cls,
                "med_l": round(med_l, 2),
                "expected_l": f"{lo:.1f}-{hi:.1f}",
            })
    return jumps, size_mismatch


def check_track_continuity(
    seq: dict,
    shifted_frames: set[int] | None = None,
    pair_dv_thr: float = 2.8,
    pair_dist_m: float = 12.0,
    single_dv_thr: float = 6.0,
    merge_dist_m: float = 1.5,
    merge_yaw_deg: float = 15.0,
) -> tuple[list[dict], list[dict]]:
    """Phát hiện tráo ID theo cặp / nhảy vận tốc bù ego và cặp track nghi đứt ID."""
    L = seq["labels"]
    shifted = shifted_frames or set()
    tracks = _track_rows(L)
    ends = collections.defaultdict(list)
    starts = collections.defaultdict(list)
    by_frame_kin = collections.defaultdict(list)

    for tid, rows in tracks.items():
        vecs = {}
        for a, b in zip(rows[:-1], rows[1:]):
            fa, fb = int(L["frame"][a]), int(L["frame"][b])
            if fb != fa + 1 or seq["ego"][fb] is None:
                continue
            dt = (seq["ts"][fb] - seq["ts"][fa]) / 1000.0
            if dt <= 0:
                continue
            T = seq["ego"][fb]
            pa = (T @ np.array([L["box"][a][0], L["box"][a][1], 1.0]))[:2]
            pb = L["box"][b][:2]
            v = (pb - pa) / dt
            vecs[fb] = v
            if (fb - 1) in vecs and fb not in shifted and (fb - 1) not in shifted:
                v_prev_rot = T[:2, :2] @ vecs[fb - 1]
                pred_b = pa + v_prev_rot * dt
                dv = float(np.linalg.norm(v - v_prev_rot))
                by_frame_kin[fb].append({
                    "track": tid,
                    "pred": pred_b,
                    "curr": pb,
                    "dv": dv,
                    "step_m": float(np.linalg.norm(pb - pa)),
                    "cls": int(L["cls"][b]),
                })
        ends[int(L["frame"][rows[-1]])].append((tid, rows[-1]))
        starts[int(L["frame"][rows[0]])].append((tid, rows[0]))

    id_swaps = []
    flagged = set()
    for fb, items in sorted(by_frame_kin.items()):
        # 1) Phát hiện cặp tráo ID: nối chéo khớp dự đoán vận tốc không đổi tốt hơn giữ nguyên
        for i in range(len(items)):
            ia = items[i]
            if ia["dv"] < pair_dv_thr:
                continue
            for j in range(i + 1, len(items)):
                ib = items[j]
                if ib["dv"] < pair_dv_thr:
                    continue
                if float(np.linalg.norm(ia["curr"] - ib["curr"])) > pair_dist_m:
                    continue
                keep_cost = float(np.linalg.norm(ia["pred"] - ia["curr"]) + np.linalg.norm(ib["pred"] - ib["curr"]))
                swap_cost = float(np.linalg.norm(ia["pred"] - ib["curr"]) + np.linalg.norm(ib["pred"] - ia["curr"]))
                if swap_cost + 1.0 < keep_cost:
                    for it in (ia, ib):
                        key = (fb, it["track"])
                        if key not in flagged:
                            flagged.add(key)
                            id_swaps.append({
                                "seq": seq["name"],
                                "track": it["track"],
                                "frame": fb,
                                "kind": "paired_swap",
                                "dv_ms": round(it["dv"], 2),
                                "step_m": round(it["step_m"], 2),
                                "partner": ib["track"] if it is ia else ia["track"],
                            })
        # 2) Phát hiện nhảy vận tốc đơn lẻ rất lớn (nghi nhảy ID sang vật khác)
        for it in items:
            key = (fb, it["track"])
            if key not in flagged and it["dv"] >= single_dv_thr:
                flagged.add(key)
                id_swaps.append({
                    "seq": seq["name"],
                    "track": it["track"],
                    "frame": fb,
                    "kind": "vel_spike",
                    "dv_ms": round(it["dv"], 2),
                    "step_m": round(it["step_m"], 2),
                    "partner": None,
                })

    merge_cands = []
    for f_prev, end_list in sorted(ends.items()):
        f_next = f_prev + 1
        if f_next not in starts or f_next >= seq["n_frames"] or seq["ego"][f_next] is None:
            continue
        if f_prev in shifted or f_next in shifted:
            continue
        T = seq["ego"][f_next]
        rot = math.atan2(float(T[1, 0]), float(T[0, 0]))
        for tid_a, ra in end_list:
            ba = L["box"][ra]
            pa = T @ np.array([ba[0], ba[1], 1.0])
            ya = float(ba[6]) + rot
            for tid_b, rb in starts[f_next]:
                if tid_a == tid_b:
                    continue
                bb = L["box"][rb]
                dist = math.hypot(float(bb[0] - pa[0]), float(bb[1] - pa[1]))
                if dist > merge_dist_m:
                    continue
                dyaw = abs(math.degrees(float(wrap(float(bb[6]) - ya))))
                if dyaw > merge_yaw_deg:
                    continue
                ratio = max(
                    max(ba[k], 1e-3) / max(bb[k], 1e-3)
                    if ba[k] >= bb[k] else max(bb[k], 1e-3) / max(ba[k], 1e-3)
                    for k in (3, 4, 5)
                )
                if ratio <= 1.3:
                    merge_cands.append({
                        "seq": seq["name"],
                        "f_from": f_prev,
                        "f_to": f_next,
                        "tracks": (tid_a, tid_b),
                        "dist_m": round(dist, 2),
                        "dyaw_deg": round(dyaw, 1),
                    })
    return id_swaps, merge_cands


def run_qa(seq_names: list[str], pack_dir: Path) -> dict:
    """Chạy đủ 5 kiểm tra QA trên danh sách sequence."""
    t0 = time.perf_counter()
    results = {
        "n_seqs": len(seq_names),
        "n_frames": 0,
        "n_boxes": 0,
        "gap_sync": [],
        "duplicates": [],
        "blind_sector_events": [],
        "empty_shifted_prc": [],
        "empty_blind_sns": [],
        "empty_ghost_lbl": [],
        "empty_occluded_far": [],
        "class_jumps": [],
        "class_size_mismatch": [],
        "id_swaps": [],
        "merge_cands": [],
        "per_seq": {},
    }

    for s in seq_names:
        seq = load_seq(s, pack=pack_dir, v1=False)
        bev = load_bev_frames(s, pack_dir)
        blind, b_events = detect_blind_sectors(bev)
        gs, shifted = check_gap_sync(seq, bev)
        dups = check_duplicates(seq)
        emp = check_empty_boxes(seq, bev, blind, shifted_frames=shifted)
        cj, csm = check_class_consistency(seq)
        sw, mc = check_track_continuity(seq, shifted_frames=shifted)

        results["n_frames"] += seq["n_frames"]
        results["n_boxes"] += len(seq["labels"]["id"])
        results["gap_sync"].extend(gs)
        results["duplicates"].extend(dups)
        for ev in b_events:
            ev["seq"] = s
            results["blind_sector_events"].append(ev)
        results["empty_shifted_prc"].extend(emp["shifted_gap_prc"])
        results["empty_blind_sns"].extend(emp["blind_sector_sns"])
        results["empty_ghost_lbl"].extend(emp["suspected_ghost_lbl"])
        results["empty_occluded_far"].extend(emp["occluded_or_far"])
        results["class_jumps"].extend(cj)
        results["class_size_mismatch"].extend(csm)
        results["id_swaps"].extend(sw)
        results["merge_cands"].extend(mc)

        ghost_tracks = {(r["seq"], r["track"]) for r in emp["suspected_ghost_lbl"]}
        results["per_seq"][s] = {
            "boxes": int(len(seq["labels"]["id"])),
            "gap_sync": len(gs),
            "dup_pairs": len(dups),
            "empty_prc": len(emp["shifted_gap_prc"]),
            "empty_sns": len(emp["blind_sector_sns"]),
            "empty_ghost": len(emp["suspected_ghost_lbl"]),
            "ghost_tracks": len(ghost_tracks),
            "empty_other": len(emp["occluded_or_far"]),
            "cls_flags": len(cj) + len(csm),
            "paired_swaps": sum(1 for r in sw if r["kind"] == "paired_swap"),
            "vel_spikes": sum(1 for r in sw if r["kind"] == "vel_spike"),
            "merge_cands": len(mc),
        }

    results["elapsed_s"] = round(time.perf_counter() - t0, 3)
    return results


def compare_with_fixes(res: dict, fixes_path: Path, pack_dir: Path) -> dict:
    """Đối chiếu tổng hợp (không in từng hộp) mức phủ của công cụ so với fixes.csv."""
    rows = list(csv.DictReader(fixes_path.read_text(encoding="utf-8-sig").splitlines()))
    seq_labels = {s: load_seq(s, pack=pack_dir, v1=False)["labels"] for s in SEQS}

    ghost_fix_boxes = set()
    ghost_fix_tracks = set()
    dup_fix_boxes = set()
    cls_fix_tracks = set()
    split_fix_points = set()
    merge_fix_pairs = set()

    dup_flag_boxes = set()
    for d in res["duplicates"]:
        for t in d["tracks"]:
            dup_flag_boxes.add((d["seq"], d["frame"], t))
    ghost_flag_boxes = {(r["seq"], r["frame"], r["track"]) for r in res["empty_ghost_lbl"]}
    ghost_flag_tracks = {(r["seq"], r["track"]) for r in res["empty_ghost_lbl"]}
    cls_flag_tracks = {(r["seq"], r["track"]) for r in res["class_jumps"] + res["class_size_mismatch"]}
    swap_flag_points = {(r["seq"], r["frame"], r["track"]) for r in res["id_swaps"]}
    merge_flag_pairs = {(r["seq"], min(r["tracks"]), max(r["tracks"])) for r in res["merge_cands"]}

    for idx, r in enumerate(rows, 1):
        op = r["op"].strip()
        s = r["seq"].strip()
        if s not in res["per_seq"]:
            continue
        if op == "delete_label":
            tid = int(float(r["track"]))
            f0 = int(float(r["a1"]))
            f1 = int(float(r["a2"] or r["a1"]))
            L = seq_labels[s]
            frames = [int(L["frame"][i]) for i in range(len(L["id"])) if int(L["id"][i]) == tid and f0 <= int(L["frame"][i]) <= f1]
            # Quy ước giống group_report.md: dòng 1–7 là hộp ma, dòng 8–16 là hộp trùng
            if idx <= 7:
                ghost_fix_tracks.add((s, tid))
                for f in frames:
                    ghost_fix_boxes.add((s, f, tid))
            else:
                for f in frames:
                    dup_fix_boxes.add((s, f, tid))
        elif op == "set_class":
            cls_fix_tracks.add((s, int(float(r["track"]))))
        elif op == "split":
            split_fix_points.add((s, int(float(r["a1"])), int(float(r["track"]))))
        elif op == "merge":
            t1, t2 = int(float(r["track"])), int(float(r["a1"]))
            if t1 < 30000 and t2 < 30000:
                merge_fix_pairs.add((s, min(t1, t2), max(t1, t2)))

    return {
        "ghost_boxes_hit": f"{len(ghost_fix_boxes & ghost_flag_boxes)}/{len(ghost_fix_boxes)}",
        "ghost_tracks_hit": f"{len(ghost_fix_tracks & ghost_flag_tracks)}/{len(ghost_fix_tracks)}",
        "dup_boxes_hit": f"{len(dup_fix_boxes & dup_flag_boxes)}/{len(dup_fix_boxes)}",
        "cls_tracks_hit": f"{len(cls_fix_tracks & cls_flag_tracks)}/{len(cls_fix_tracks)}",
        "split_points_hit": f"{len(split_fix_points & swap_flag_points)}/{len(split_fix_points)}",
        "merge_pairs_hit": f"{len(merge_fix_pairs & merge_flag_pairs)}/{len(merge_fix_pairs)}",
    }


def print_summary(res: dict, cmp_stats: dict | None = None) -> None:
    print(f"CVAT Pre-Close QA (NHOM36) · {res['n_seqs']} sequence · {res['n_frames']} frame · {res['n_boxes']} hộp nhãn · {res['elapsed_s']:.2f} s")
    print("(Chạy độc lập với dự đoán mô hình; mặc định chỉ in số tổng hợp.)")
    print()
    hdr = f"{'Sequence':<12}{'Hộp':>6}{'Gap':>5}{'Trùng':>7}{'0-PRC':>7}{'0-SNS':>7}{'0-Ma':>7}{'0-Khác':>8}{'Class':>7}{'Tráo':>6}{'VọtV':>6}{'Gộp':>5}"
    print(hdr)
    print("-" * len(hdr))
    for s, st in res["per_seq"].items():
        print(
            f"{s:<12}{st['boxes']:>6}{st['gap_sync']:>5}{st['dup_pairs']:>7}"
            f"{st['empty_prc']:>7}{st['empty_sns']:>7}{st['empty_ghost']:>7}{st['empty_other']:>8}"
            f"{st['cls_flags']:>7}{st['paired_swaps']:>6}{st['vel_spikes']:>6}{st['merge_cands']:>5}"
        )
    print("-" * len(hdr))
    tot_empty = (
        len(res["empty_shifted_prc"]) + len(res["empty_blind_sns"])
        + len(res["empty_ghost_lbl"]) + len(res["empty_occluded_far"])
    )
    tot_paired = sum(1 for r in res["id_swaps"] if r["kind"] == "paired_swap")
    tot_spike = sum(1 for r in res["id_swaps"] if r["kind"] == "vel_spike")
    print(
        f"{'TỔNG':<12}{res['n_boxes']:>6}{len(res['gap_sync']):>5}{len(res['duplicates']):>7}"
        f"{len(res['empty_shifted_prc']):>7}{len(res['empty_blind_sns']):>7}{len(res['empty_ghost_lbl']):>7}{len(res['empty_occluded_far']):>8}"
        f"{len(res['class_jumps']) + len(res['class_size_mismatch']):>7}{tot_paired:>6}{tot_spike:>6}{len(res['merge_cands']):>5}"
    )
    if res["gap_sync"]:
        print("\nCảnh báo lệch frame sau khoảng đứt (PRC):")
        for g in res["gap_sync"]:
            print(f"  - {g['seq']} {g['window']} (gap f{g['gap']}): d=0 {g['hit_d0']} -> d={g['best_shift']:+d} {g['hit_best']} (+{g['gain_pp']:.1f} điểm %)")
    n_ghost_tr = len({(r["seq"], r["track"]) for r in res["empty_ghost_lbl"]})
    n_blind_seqs = len({e["seq"] for e in res["blind_sector_events"]})
    print(
        f"\nTách hộp 0 điểm ({tot_empty} hộp): {len(res['empty_shifted_prc'])} lệch frame PRC | "
        f"{len(res['empty_blind_sns'])} vùng mù sector SNS ({n_blind_seqs} seq) | "
        f"{len(res['empty_ghost_lbl'])} nghi ma LBL ({n_ghost_tr} track) | "
        f"{len(res['empty_occluded_far'])} bị che/xa."
    )
    if cmp_stats:
        print("\nĐối chiếu mức phủ so với ket-qua/fixes.csv (30 thao tác xác nhận):")
        print(f"  - Hộp ma (dòng 1–7): {cmp_stats['ghost_boxes_hit']} hộp ({cmp_stats['ghost_tracks_hit']} track)")
        print(f"  - Hộp trùng (dòng 8–16): {cmp_stats['dup_boxes_hit']} hộp")
        print(f"  - Sai/nhảy class (dòng 17–24): {cmp_stats['cls_tracks_hit']} track")
        print(f"  - Điểm tách tráo ID (split): {cmp_stats['split_points_hit']} điểm")
        print(f"  - Cặp đứt ID gốc (merge): {cmp_stats['merge_pairs_hit']} cặp")


def print_details(res: dict) -> None:
    print("\n=== CHI TIẾT CẢNH BÁO (CHỈ DÙNG CỤC BỘ KHI DEMO) ===")
    print(f"\n[1] Hộp trùng IoU > 0.5 ({len(res['duplicates'])} cặp):")
    by_pair = collections.defaultdict(list)
    for d in res["duplicates"]:
        by_pair[(d["seq"], d["tracks"])].append((d["frame"], d["iou"]))
    for (s, (ta, tb)), items in sorted(by_pair.items()):
        fs = [f for f, _ in items]
        print(f"  {s} L{ta}/L{tb}: {len(items)} frame (f{min(fs)}-f{max(fs)}), IoU max={max(v for _, v in items):.3f}")

    print(f"\n[2] Track nghi hộp ma ({len(res['empty_ghost_lbl'])} hộp):")
    by_tr = collections.defaultdict(list)
    for r in res["empty_ghost_lbl"]:
        by_tr[(r["seq"], r["track"])].append(r)
    for (s, tid), items in sorted(by_tr.items()):
        fs = [r["frame"] for r in items]
        print(f"  {s} L{tid}: {len(items)}/{items[0]['track_len']} frame (f{min(fs)}-f{max(fs)}), d~{items[0]['dist']} m, pad_pts={items[0].get('pad_pts')}")

    print(f"\n[3] Nhảy class ({len(res['class_jumps'])}) & lệch kích thước class ({len(res['class_size_mismatch'])}):")
    for r in res["class_jumps"]:
        print(f"  JUMP {r['seq']} L{r['track']}: classes={r['classes']} ({r['n_frames']}f)")
    for r in res["class_size_mismatch"]:
        print(f"  SIZE {r['seq']} L{r['track']}: cls={r['cls']} ({CLASS_NAMES[r['cls']]}), med_l={r['med_l']} m (chuẩn {r['expected_l']} m)")

    print(f"\n[4] Tráo ID / vọt vận tốc ({len(res['id_swaps'])}) & gợi ý gộp ({len(res['merge_cands'])}):")
    for r in res["id_swaps"]:
        tag = f"SWAP<->L{r['partner']}" if r["kind"] == "paired_swap" else "SPIKE"
        print(f"  {tag} {r['seq']} L{r['track']} @ f{r['frame']}: dv={r['dv_ms']} m/s, bước={r['step_m']} m")
    for r in res["merge_cands"]:
        print(f"  MERGE {r['seq']} L{r['tracks'][0]}+L{r['tracks'][1]} (f{r['f_from']}->f{r['f_to']}): d={r['dist_m']} m, dyaw={r['dyaw_deg']}°")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seq", nargs="+", default=SEQS, help="Danh sách sequence cần kiểm (mặc định cả 5)")
    ap.add_argument("--pack", type=Path, default=None, help="Đường dẫn thư mục student_pack/")
    ap.add_argument("--details", action="store_true", help="In danh sách track/frame chi tiết (chỉ chạy cục bộ)")
    ap.add_argument("--compare-fixes", type=Path, default=None, help="Đối chiếu tổng hợp với fixes.csv")
    ap.add_argument("--json-summary", type=Path, default=None, help="Ghi tóm tắt tổng hợp ra tệp JSON")
    args = ap.parse_args(argv)

    seqs = [s if s.startswith("sequence_") else f"sequence_{int(s):02d}" for s in args.seq]
    pack_dir = find_pack(args.pack)
    res = run_qa(seqs, pack_dir)
    cmp_stats = compare_with_fixes(res, args.compare_fixes, pack_dir) if args.compare_fixes else None
    print_summary(res, cmp_stats)
    if args.details:
        print_details(res)
    if args.json_summary:
        payload = {
            "n_seqs": res["n_seqs"],
            "n_frames": res["n_frames"],
            "n_boxes": res["n_boxes"],
            "elapsed_s": res["elapsed_s"],
            "per_seq": res["per_seq"],
            "gap_sync": res["gap_sync"],
            "compare_fixes": cmp_stats,
        }
        args.json_summary.parent.mkdir(parents=True, exist_ok=True)
        args.json_summary.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
