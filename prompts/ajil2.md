# Ажил 2: Код → нэгжийн тест

## 2а. Спецификаци + код

- **AI:** Claude Code, загвар Claude Opus 5.5 (`claude-opus-5-5`)
- **Огноо:** 2026-12-16
- **Хэлбэр:** Промптыг Claude Code сессийн дотор агент томьёолж, өөрөө гүйцэтгэсэн. Агент лабын даалгаврыг урьдчилан уншсан байсан.

### Промпт

```text
Доорх validators.py файлын docstring нь СПЕЦИФИКАЦИ, код нь хэрэгжүүлэлт.
is_valid_email ба password_strength функцэд pytest тестүүд бич.
- Дүрэм бүрийг зөрчсөн ба хангасан тохиолдлоор, мөн зааг утгаар шалга.
- Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич.
- Спецификаци тодорхойгүй бол сонгосон тайлбараа comment-оор тэмдэглэ.

(энд starter commit дэх validators.py-г docstring-тэй нь бүтнээр нь өгсөн)
```

### Хариулт

Гаралтыг засаагүйгээр [tests_ai/test_validators.py](../tests_ai/test_validators.py)-д хадгалсан. Тодорхойгүй хоёр утгад сонгосон тайлбар:

- `a@.com` → `True`: спецификаци `.` байхыг л шаарддаг, байрлалыг нь заагаагүй.
- `A@TEST.COM` → `False`: домэйн нэр том, жижиг үсэг ялгадаггүй.

## 2б. Зөвхөн код (docstring-гүй)

- **AI:** ChatGPT (үнэгүй хувилбар), загвар GPT-6
- **Огноо:** 2026-12-16
- **Хэлбэр:** Промптыг Claude Code бэлдсэн, би ChatGPT-д өөрөө илгээсэн. ChatGPT-д спецификаци өгөөгүй.

### Промпт

```text
Энэ Python кодод pytest тестүүд бич. Модулийн нэр validators.

def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

### Хариулт

Тестийн кодыг засаагүйгээр [tests_ai_code_only/test_validators.py](../tests_ai_code_only/test_validators.py)-д хадгалсан. Хариултын тайлбар хэсгээс:

```text
Хүлээгдэж буй үр дүн: 15 тест амжилттай

is_valid_email():
- @ тэмдэг байгаа эсэх
- @test.com домэйнээр төгссөн эсэх
- Зөв болон буруу имэйл
- Хоосон string
password_strength():
- 8-аас бага тэмдэгттэй нууц үг → weak
- 8-аас дээш тэмдэгттэй, зөвхөн үсэгтэй → medium
- 8-аас дээш тэмдэгттэй, зөвхөн тоотой → medium
- Үсэг болон тоо хосолсон → strong
- Хоосон нууц үг → weak
```
