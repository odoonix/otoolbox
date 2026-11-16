تنظیم‌های VS Code workspace
===========================

در معماری Otoolbox، منبع ``odoo-dev.code-workspace`` مسئول تنظیم‌های محیط
توسعهٔ VS Code است. این منبع را می‌توان از طریق ابزارهای MCP بازسازی یا
به‌روزرسانی کرد.

ایجاد یا بازسازی تنظیم‌ها
-------------------------

ابزار ``init_vscode_workspace()`` بدون پارامتر اجرا می‌شود و چرخه‌عمر ``init``
را فقط روی منبع ``odoo-dev.code-workspace`` اجرا می‌کند. این کار تنظیم‌های
موردنیاز را از نو ایجاد می‌کند.

.. code-block:: console

   otoolbox run init --tags odoo-dev.code-workspace

به‌روزرسانی تنظیم‌ها
--------------------

ابزار ``update_vscode_workspace()`` بدون پارامتر اجرا می‌شود و چرخه‌عمر
``update`` را فقط روی منبع ``odoo-dev.code-workspace`` اجرا می‌کند.

.. code-block:: console

   otoolbox run update --tags odoo-dev.code-workspace

هر دو ابزار workspace جاری را هدف می‌گیرند و نتیجه یا خطای پردازش را به عامل
گزارش می‌کنند.
