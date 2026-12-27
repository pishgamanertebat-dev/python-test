# فهرست کارها

یک برنامهٔ سادهٔ خط فرمان برای مدیریت کارها با پایتون ۳؛ بدون نیاز به نصب کتابخانهٔ اضافی.

## اجرا

```sh
python3 todo.py add "خرید نان"
python3 todo.py list
python3 todo.py done 1
python3 todo.py remove 1
```

کارها در فایل `tasks.json` در پوشهٔ جاری ذخیره می‌شوند. برای انتخاب فایل دیگری، گزینهٔ `--file` را پیش از دستور بیاورید؛ مانند `python3 todo.py --file my-tasks.json list`. شمارهٔ هر کار در خروجی `list` نمایش داده می‌شود.

## اجرای تست‌ها

```sh
python3 -m unittest discover -s tests -v
```
