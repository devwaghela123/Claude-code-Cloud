"""Generate Tier 2 Contact Sheet for AVITOR Standard 3D Asset Library."""
import os, subprocess, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
STANDARD = os.path.join(REPO, "assets", "standard")
OUT = os.path.join(STANDARD, "TIER2_contact_sheet.jpg")

ASSETS = [
    ("vrf_outdoor", "10 vrf_outdoor"),
    ("split_outdoor", "11 split_outdoor"),
    ("wall_split_indoor", "12 wall_split_indoor"),
    ("copper_lineset", "13 copper_lineset"),
    ("geyser", "14 geyser"),
    ("power_socket", "15 power_socket"),
    ("db_meter", "16 db_meter"),
    ("boiler", "17 boiler"),
    ("chiller_air", "18 chiller_air"),
    ("instant_heater", "19 instant_heater"),
]

ffmpeg_bin = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

def main():
    row_images = []
    tmp_dir = "/tmp/tier2_contact"
    os.makedirs(tmp_dir, exist_ok=True)

    target_w, target_h = 1920, 640

    for i, (asset_id, title) in enumerate(ASSETS):
        proof = os.path.join(STANDARD, asset_id, "proof.jpg")
        if not os.path.exists(proof):
            raise FileNotFoundError(f"Missing proof for {asset_id} at {proof}")
        
        row_out = os.path.join(tmp_dir, f"row_{i:02d}_{asset_id}.jpg")
        vf = f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:color=0x151618"
        cmd = [
            ffmpeg_bin, "-y", "-v", "error",
            "-i", proof,
            "-vf", vf,
            "-q:v", "2",
            row_out
        ]
        subprocess.check_call(cmd)
        row_images.append(row_out)

    inputs = []
    for r in row_images:
        inputs.extend(["-i", r])

    filter_complex = f"vstack=inputs={len(row_images)}"
    cmd_stack = [
        ffmpeg_bin, "-y", "-v", "error",
        *inputs,
        "-filter_complex", filter_complex,
        "-q:v", "2",
        OUT
    ]
    subprocess.check_call(cmd_stack)
    print(f"TIER 2 CONTACT SHEET CREATED: {OUT}")
    sz = os.path.getsize(OUT)
    print(f"Size: {sz / 1024:.1f} KB")

if __name__ == "__main__":
    main()

