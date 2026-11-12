"""Generate Tier 3 Contact Sheet for AVITOR Standard 3D Asset Library."""
import os, subprocess, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
STANDARD = os.path.join(REPO, "assets", "standard")
OUT = os.path.join(STANDARD, "TIER3_contact_sheet.jpg")

ASSETS = [
    ("false_ceiling", "20 false_ceiling"),
    ("access_panel", "21 access_panel"),
    ("hvac_shaft", "22 hvac_shaft"),
    ("equipment_pad", "23 equipment_pad"),
    ("cable_tray", "24 cable_tray"),
    ("riser_shaft", "25 riser_shaft"),
    ("roof_parapet", "26 roof_parapet"),
    ("overhead_tank", "27 overhead_tank"),
    ("ladder_railing", "28 ladder_railing"),
    ("window_unit", "29 window_unit"),
    ("door_set", "30 door_set"),
    ("service_door", "31 service_door"),
]

ffmpeg_bin = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

def main():
    row_images = []
    tmp_dir = "/tmp/tier3_contact"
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
    
    n = len(row_images)
    filter_complex = f"vstack=inputs={n}"

    cmd = [
        ffmpeg_bin, "-y", "-v", "error",
        *inputs,
        "-filter_complex", filter_complex,
        "-q:v", "3",
        OUT
    ]
    subprocess.check_call(cmd)
    print(f"Generated {OUT} ({os.path.getsize(OUT) / 1024:.1f} KB)")

if __name__ == "__main__":
    main()
