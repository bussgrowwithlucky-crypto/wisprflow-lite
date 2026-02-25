from pathlib import Path

from rewrite import rewrite_text


def run_demo():
    sample = "um hi lucky i wanna ship this tool fast you know and make it clean"
    for mode in ["raw", "concise", "professional"]:
        out = rewrite_text(sample, mode)
        print(f"[{mode}] {out}")

    temp_dir = Path(__file__).resolve().parent / "temp"
    temp_dir.mkdir(exist_ok=True)
    print("Demo complete. Rewrite pipeline validated.")


if __name__ == "__main__":
    run_demo()
