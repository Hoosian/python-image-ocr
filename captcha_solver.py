import requests
import base64
import io
import sys

# 优先使用 ddddocr，安装失败则提示
# pip install ddddocr
import ddddocr


def fetch_captcha(url):
    """访问接口获取验证码"""
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") != 200:
            raise Exception(f"接口返回错误: {data.get('msg')}")
        img_b64 = data["data"]["img"]
        uuid = data["data"]["uuid"]
        return img_b64, uuid
    except Exception as e:
        print(f"获取验证码失败: {e}", file=sys.stderr)
        sys.exit(1)


def recognize_captcha(img_b64):
    """识别 base64 图片中的 4 位数字验证码"""
    try:
        # 去掉可能的 data:image/png;base64, 前缀
        if "," in img_b64:
            img_b64 = img_b64.split(",")[1]

        img_bytes = base64.b64decode(img_b64)
        ocr = ddddocr.DdddOcr(show_ad=False)
        result = ocr.classification(img_bytes)

        # 只保留数字，取前4位
        digits = "".join(filter(str.isdigit, result))
        return digits[:4] if len(digits) >= 4 else digits
    except Exception as e:
        print(f"识别验证码失败: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    # 接口地址，按需修改
    captcha_url = "http://localhost:8080/captchaImage"

    print("正在获取验证码...")
    img_b64, uuid = fetch_captcha(captcha_url)

    print("正在识别验证码...")
    code = recognize_captcha(img_b64)

    # 返回结果（JMeter 可通过 OS Process Sampler 捕获 stdout）
    result = {
        "uuid": uuid,
        "captchaCode": code
    }
    print(result)
    return result


if __name__ == "__main__":
    main()
