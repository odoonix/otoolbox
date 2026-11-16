افزودن مخزن GitHub
==================

برای افزودن و مقداردهی اولیهٔ یک مخزن در workspace، عامل از ابزار
``add_github_repository`` استفاده می‌کند.

پارامترها
---------

این ابزار دو ورودی جداگانه می‌گیرد:

* ``organization``: نام سازمان GitHub، مانند ``oca``.
* ``repository``: نام مخزن در آن سازمان، مانند ``server-tool``.

نام سازمان و مخزن را جداگانه بفرستید؛ URL یا مقدار ترکیبی ``oca/server-tool``
را به‌جای یکی از پارامترها وارد نکنید.

نمونه
-----

درخواست «add oca/server-tool to the workspace» با این ورودی‌ها اجرا می‌شود:

.. code-block:: text

   organization: oca
   repository: server-tool

ابزار مخزن را به فهرست منابع اضافه می‌کند، مراحل init و verify آن را اجرا
می‌کند و تنظیم‌های فایل workspace مربوط به VS Code را به‌روز می‌کند. در صورت
شکست پردازش، خطا به عامل گزارش می‌شود.

معادل خط فرمان
--------------

.. code-block:: console

   otoolbox repo add oca/server-tool
