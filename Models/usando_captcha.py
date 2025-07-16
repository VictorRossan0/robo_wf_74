# pegar uma imagem de captcha
from resolver_captcha import quebrar_captcha

try:
    textos_captcha = quebrar_captcha()
    if textos_captcha:
        for i, texto in enumerate(textos_captcha, 1):
            print(f"Texto do CAPTCHA {i}: {texto}")
    else:
        print("Nenhum CAPTCHA foi resolvido.")
except Exception as e:
    print(f"Erro ao resolver CAPTCHA: {e}")
# resolver essa imagem de captcha