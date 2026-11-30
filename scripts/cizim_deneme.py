from content_creator.altyapi.depo import BUCKET, s3
from content_creator.uretim.gorseller import gorsel_uret_ve_kaydet

sonuc = gorsel_uret_ve_kaydet(
    "16-bit pixel art scene from a 2D mobile idle RPG, crisp hard pixel edges. "
    "A knight in silver armor swings a sword at a green slime on a forest path. "
    "No blur, no text, no letters."
)
print(sonuc)

link = s3.generate_presigned_url(
    "get_object", Params={"Bucket": BUCKET, "Key": sonuc["depo_anahtari"]}, ExpiresIn=600
)
print(link)
