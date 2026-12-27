# Python Test

یک ماشین‌حساب سادهٔ خط فرمان با پایتون؛ بدون نیاز به نصب کتابخانهٔ اضافی.

## اجرا

به پایتون ۳ نیاز دارید. نمونه:

```sh
python3 calculator.py add 2 3
# 5.0
python3 calculator.py divide 10 2
# 5.0
```

عملیات‌های موجود: `add` (جمع)، `subtract` (تفریق)، `multiply` (ضرب) و `divide` (تقسیم).

## اجرای تست‌ها

```sh
python3 -m unittest discover -s tests -v
```
