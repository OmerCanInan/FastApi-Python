import torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor, BitsAndBytesConfig
import gc

MODEL_ADI = "Qwen/Qwen3-VL-2B-Instruct"

GOZLEM_SORUSU = (
    "Bu ekran görüntüsünü incele. Yorum yapma, sadece gördüklerini yaz.\n"
    "Şu başlıklarla cevap ver:\n"
    "TÜR: oyun mu, uygulama mı, başka bir şey mi\n"
    "YAZILAR: ekranda okunabilen bütün yazıları aynen, çevirmeden, satır satır yaz\n"
    "ÖĞELER: karakterleri, nesneleri, butonları, menüleri ve simgeleri listele\n"
    "SAHNE: ekranda ne olduğunu 1-2 kısa cümleyle anlat"
)
_model = None
_isleyici = None


def _model_getir():
    global _model, _isleyici
    if _model is None:
        ayar = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
        )
        _model = AutoModelForImageTextToText.from_pretrained(
            MODEL_ADI, quantization_config=ayar, device_map="auto"
        )
        _isleyici = AutoProcessor.from_pretrained(MODEL_ADI)
    return _model, _isleyici

def fotografa_sor(yol: str, soru: str, uzunluk: int = 300) -> str:
    model, isleyici = _model_getir()
    goruntu = goruntu = _rgb_yap(Image.open(yol))
    mesajlar = [{
        "role": "user",
        "content": [
            {"type": "image", "image": goruntu},
            {"type": "text", "text": soru},
        ],
    }]
    girdi = isleyici.apply_chat_template(
        mesajlar, tokenize=True, add_generation_prompt=True,
        return_dict=True, return_tensors="pt",
    ).to(model.device)
    with torch.no_grad():
                cikti = model.generate(
            **girdi, max_new_tokens=uzunluk, do_sample=False, repetition_penalty=1.15
        )
    yeni = cikti[:, girdi["input_ids"].shape[1]:]
    return isleyici.batch_decode(yeni, skip_special_tokens=True)[0].strip()

def modeli_bosalt() -> None:
    global _model, _isleyici
    _model = None
    _isleyici = None
    gc.collect()
    torch.cuda.empty_cache()

def fotografi_acikla(yol: str) -> str:
    return fotografa_sor(yol, GOZLEM_SORUSU, uzunluk=400)

def _rgb_yap(goruntu: Image.Image) -> Image.Image:
    if goruntu.mode in ("RGBA", "LA") or "transparency" in goruntu.info:
        goruntu = goruntu.convert("RGBA")
        zemin = Image.new("RGB", goruntu.size, (255, 255, 255))
        zemin.paste(goruntu, mask=goruntu.getchannel("A"))
        return zemin
    return goruntu.convert("RGB")