"""Shared visual contract for initial submission and resumed runs."""
import struct
import zlib

from .flow import require


def geometry(frame):
    require(isinstance(frame, dict), "Expected a visual frame")
    viewport, boxes = frame.get("viewport"), frame.get("boxes")
    require(isinstance(viewport, list) and len(viewport) == 2 and
            all(type(n) is int and 0 < n <= 32768 for n in viewport), "Invalid viewport")
    require(isinstance(boxes, dict) and boxes, "Missing landmark boxes")
    for name, rect in boxes.items():
        require(isinstance(name, str) and name.strip() and isinstance(rect, list) and len(rect) == 4 and
                all(type(n) in (float, int) and -1e7 < n < 1e7 for n in rect) and
                rect[2] > 0 and rect[3] > 0, "Invalid landmark box")
    return viewport, boxes


def visual_result(targets, measurements):
    require(isinstance(measurements, dict) and measurements.keys() == targets.keys(), "Missing visual measurements")
    result = {}
    for name, spec in targets.items():
        actual = measurements.get(name)
        viewport, boxes = geometry(actual)
        require(viewport == spec["viewport"] and boxes.keys() == spec["boxes"].keys(),
                f"Wrong viewport or landmarks for {name}")
        require(type(actual.get("overflow_px")) in (float, int) and actual["overflow_px"] == 0
                and actual.get("reduced_motion_checked") is True and actual.get("keyboard_checked") is True,
                f"Overflow or incomplete interaction checks for {name}")
        delta = max(abs(a - b) for k, rect in boxes.items() for a, b in zip(rect, spec["boxes"][k]))
        require(delta <= spec["tolerance"], f"Layout drift in {name} ({delta:g} CSS px)")
        result[name] = dict(viewport=viewport, boxes=boxes, max_delta=delta,
                            overflow_px=0, reduced_motion_checked=True, keyboard_checked=True)
    return result


def verify_capture(source, viewport):
    """Check the PNG container and dimensions. Appearance needs separate review."""
    with source.open("rb") as stream:
        require(stream.read(8) == b"\x89PNG\r\n\x1a\n", "Expected a PNG capture")
        first, data = True, False
        while True:
            header = stream.read(8)
            require(len(header) == 8, "Truncated PNG")
            size, kind = struct.unpack(">I4s", header)
            require(size <= 64 * 1024 * 1024, "Oversized PNG chunk")
            payload = stream.read(size)
            crc = stream.read(4)
            require(len(payload) == size and crc == struct.pack(">I", zlib.crc32(payload, zlib.crc32(kind))),
                    "Corrupt PNG chunk")
            if first:
                require(kind == b"IHDR" and size == 13 and list(struct.unpack(">II", payload[:8])) == viewport,
                        "Expected a PNG viewport capture at one device pixel per CSS pixel")
                first = False
            elif kind == b"IDAT":
                data |= size > 0
            elif kind == b"IEND":
                require(data and size == 0 and not stream.read(1), "Incomplete PNG")
                return


def captures(project, ci):
    result = {}
    for case in ci.get("visual_frames", {}):
        path = project.local(ci["case_artifacts"][case])
        if path.exists():
            stat = path.stat()
            result[case] = (stat.st_ino, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size)
    return result


def require_frames(ci):
    frames = ci.get("visual_frames")
    require(isinstance(frames, dict) and frames and set(frames) <= set(ci.get("case_artifacts", {})),
            "UI verification requires visual_frames bound to CI screenshots. Invalidate ci and declare frames.")
    widths = set()
    for frame in frames.values():
        widths.add(geometry(frame)[0][0])
        require(type(frame.get("tolerance")) in (int, float) and 0 <= frame["tolerance"] <= 4,
                "Expected visual tolerance between 0 and 4 CSS px")
    require(len(widths) >= 2, "Include narrow and wide visual frames")
    return frames


def ui_expected(run, ci):
    return run.get("needs_ui") is True or ci.get("surface") == "ui" or "visual_frames" in ci
