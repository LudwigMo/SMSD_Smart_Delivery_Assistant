"""Demo-QR-Codes; KI-Unterstützung: ChatGPT. / 生成演示二维码。"""
from pathlib import Path
import qrcode
from main import load_packages

if __name__=='__main__':
    target=Path(__file__).resolve().parents[1]/'data'/'qr'
    target.mkdir(exist_ok=True)
    for pid in load_packages():
        qrcode.make(pid).save(target/f'{pid}.png')
    print(f'QR-Codes: {target}')
