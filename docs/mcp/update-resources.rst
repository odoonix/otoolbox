به‌روزرسانی منابع
=================

ابزارهای به‌روزرسانی MCP چرخه‌عمر عمومی ``update`` را روی resourceهای
workspace اجرا می‌کنند. بسته به درخواست کاربر، عامل باید یک مخزن، مخزن‌های
یک سازمان یا همهٔ resourceها را انتخاب کند.

به‌روزرسانی یک مخزن
-------------------

از ابزار ``update_repository(organization, repository)`` برای به‌روزرسانی یک
مخزن استفاده کنید. هر دو پارامتر نام هستند، نه URL:

* ``organization``: نام سازمان GitHub، مانند ``oca``.
* ``repository``: نام مخزن در آن سازمان، مانند ``server-tool``.

برای نمونه، درخواست «update oca/server-tool» فقط همان مخزن را هدف می‌گیرد.
معادل CLI:

.. code-block:: console

   otoolbox run update --tags oca/server-tool

به‌روزرسانی یک سازمان
--------------------

از ابزار ``update_organization(organization)`` برای به‌روزرسانی تمام مخزن‌های
یک سازمان استفاده کنید. مقدار ``organization`` فقط نام سازمان است؛ پیشوند
``org:`` یا URL را به ابزار ندهید. برای نمونه، درخواست «update all repositories
in oca» با ``organization="oca"`` اجرا می‌شود.

معادل CLI از تگ ``org:<organization>`` استفاده می‌کند:

.. code-block:: console

   otoolbox run update --tags org:oca
   otoolbox run update --tags org:odoo

به‌روزرسانی همهٔ منابع
----------------------

ابزار ``update_all_resources()`` هیچ پارامتری نمی‌گیرد و فرآیند update را روی
تمام resourceهای workspace اجرا می‌کند. از آن فقط زمانی استفاده کنید که کاربر
به‌روزرسانی کل workspace را خواسته باشد.

.. code-block:: console

   otoolbox run update

در صورت نبودن منبع مطابق فیلتر یا شکست پردازش، ابزار خطا می‌دهد. نتیجهٔ پردازش
هر منبع نیز به عامل برگردانده می‌شود.
