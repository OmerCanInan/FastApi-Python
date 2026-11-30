from pathlib import Path

from content_creator.modeller.gorsel_uretici import gorsel_uret

prompt = (
    "Edit the reference image. Keep the exact same scene, first-person camera angle, "
    "weapon sight and composition. Only change the time of day to golden sunset "
    "with warm orange light and long shadows. No new text."
)

for ad, refs in [("duzenleme", ["veri/battlefieldGameplay.jpg"])]:
    try:
        Path(f"veri/{ad}.jpg").write_bytes(gorsel_uret(prompt, referanslar=refs))
        print(f"{ad}: tamam")
    except RuntimeError as hata:
        print(f"{ad}: {hata}")