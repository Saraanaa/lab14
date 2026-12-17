# Ажил 2 — AI Prompt (тест бичүүлэх)

- AI: ChatGPT
- Model: GPT-6.2
- Огноо: 2026-12-17

## Prompt 1 — Файлыг БҮТНЭЭР нь (спецификаци + код) өгсөн

Доорх validators.py файлыг бүтнээр нь өгье: эхэд нь docstring-д СПЕЦИФИКАЦИ
(бизнесийн шаардлагын 4 дүрэм), дараа нь хэрэгжүүлэлт бий. Надад pytest
нэгжийн тестүүд бич. Чухал: хэрэв код спецификациас зөрж байвал тестийг
ХЭРЭГЖҮҮЛЭЛТИЙН дагуу биш, СПЕЦИФИКАЦИЙН дагуу бич. Хүлээгдэх үр дүн
бүрийг спецификацийн дүрмээр тайлбарла.

```
(validators.py бүтэн агуулга — docstring + is_valid_email + password_strength)
```

## AI-ийн хариулт (товч)

AI дараах тестүүдийг санал болгосон (бүтэн кодыг `tests_ai/test_validators.py`-д хадгалсан):

`TestIsValidEmail`:
- valid email-ууд: `user@example.com`, `first.last@sub.example.org`, `a@b.co`,
  `user+tag@mail.example.mn`, `user@my-domain.com`
- '@' яг нэг: `userexample.com`, `a@b@c.com`
- домэйнд '.' байхгүй: `user@example`, `user@localhost`
- '@'-ийн өмнө хоосон: `@example.com`
- test.com хориглолт: `user@test.com` → False; `user@sub.test.com` → True
- хоосон string → False

`TestPasswordStrength`:
- weak: `abc1234`, `a1`, `Ab1!xyz` (урт < 8)
- strong: `abcd1234`, `Password1`, `12345678a`
- medium: `12345678`, `abcdefgh`
- boundary: `abcd1234` != 'weak'

## AI-ийн тэмдэглэл

AI өөрөө «`is_valid_email` нь спецификацийн 2, 3, 4-р дүрмийг хэрэгжүүлээгүй
байна» гэдгийг тестийн хүлээлтээр тодорхой илэрхийлсэн (жишээ нь `user@example`
→ False). Мөн `a@b@c.com` → False гэж таамагласан нь spec 1-ийн шууд утга.

## Prompt 2 — ЗӨВХӨН КОД (docstring-гүй) өгсөн туршилт

Доорх функцийг өгөөд нэгжийн тест бич:

```
def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True
```

AI-ийн хариулт: код нь зөвхөн «'@' байгаа эсэх» ба «test.com-оор төгссөн эсэх»-ийг
шалгаж байгааг ажиглаад, тестийг кодօос үүсгэсэн: `user@example.com` → True,
`user@localhost` → True (!!), `a@b@c.com` → True (!!), `user@test.com` → False.
Тиймээс docstring-гүй үед AI «код гэж юу хийдэг вэ» гэсэн талд зогсоод,
`user@localhost`-ыг VALID гэж хүлээдэг тест бичсэн — спецификацитай огт зөрсөн.
Энэ нь «AI юуг үнэн гэж үзэх нь оролтоос хамаардаг» гэдгийг харуулна.
