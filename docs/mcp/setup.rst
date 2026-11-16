نصب و اتصال به VS Code
======================

وابستگی MCP اختیاری است و به نصب معمول Otoolbox اضافه نشده است. برای نصب سرور:

.. code-block:: console

   pip install "otoolbox[mcp]"

پس از نصب، فرمان ``otoolbox-mcp`` در دسترس است.

تنظیم VS Code
-------------

در ریشهٔ workspace، فایل ``.vscode/mcp.json`` را ایجاد و سرور را در بخش
``servers`` تعریف کنید:

.. code-block:: json

   {
     "servers": {
       "otoolbox": {
         "type": "stdio",
         "command": "otoolbox-mcp",
         "args": [],
         "cwd": "${workspaceFolder}"
       }
     }
   }

اگر فرمان در PATH محیط VS Code در دسترس نیست، مقدار ``command`` را با مسیر
کامل محیط Python نصب‌شده جایگزین کنید؛ برای نمونه
``/path/to/venv/bin/otoolbox-mcp``. مقدار ``cwd`` باعث می‌شود Otoolbox پوشهٔ
جاری را به‌عنوان workspace فعال تشخیص دهد.

اجرای دستی
----------

سرور را می‌توان با فرمان زیر اجرا کرد:

.. code-block:: console

   otoolbox-mcp

این فرمان برای اتصال MCP منتظر پیام روی stdin می‌ماند؛ آن را به‌عنوان یک
فرمان تعاملی عادی اجرا نکنید.
