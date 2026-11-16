تمام موارد زیر رو باید به mcp اضافه کنی و بعد در مستند و راهنمای کاربری آن
هم اضافه کنی و توضیح بدهی


update a repository
----------------------------

حالا فرآیند اپدیت کردن یک مخزن را می‌خواهیم انجام دهیم.
برای این کار دستور زیر باید اجرا شود:


```bash
otoolbox run update --tags {organization}/{repository}
```

که در آن

- organization : an organization name on github
- repository: repository name in that organization


دستور run یکی از پردازش‌های عمومی otoolbox را اجرا می‌کند.

فرآیند update برای به روز کردن resource هایی است که در محیط کاری
تعریف شده اند.

هر مخزن یک resource است.


هر منبع یک فهرست از برچسب‌ها دارد که ممکن است به صورت خودکار به آن 
اضافه شده باشد.

یک برچست که به صورت خودکار به منبع‌ اضافه می شود نام شرکت و نام 
خود مخزن است

تگ در دستور بالا تعیین می‌کند که تنها مخزن مورد نظر اپدیت شود.


update an organization
-----------------------

دستور زیر باعث به روز شدن تمام مخزن‌هایی می‌شود که در یک شرکت تعریف شده
است

```bash
otoolbox run update --tags org:{organization}
```

برای نمونه دستور زیر تمام منابع تعریف شده در oca را اپدیت می‌کند


```bash
otoolbox run update --tags org:oca
```

دستور زیر هم تمام مخزن‌هایی که در odoo است



```bash
otoolbox run update --tags org:odoo
```


update all resources
--------------------------------

اگر هیچ تگی اضافه نشود تمام منابه به روز می‌شوند


```bash
otoolbox run update
```








