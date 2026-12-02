================================
مدیریت workspace مشتری
================================

دستورهایی که با ``customer-`` شروع می‌شوند، چرخهٔ ساخت و نگهداری محیط توسعهٔ یک
مشتری را مدیریت می‌کنند. این دستورها از کاربر فعلی سیستم استفاده می‌کنند و برای
کار عادی به ``sudo``، تغییر کاربر یا اتصال SSH محلی نیاز ندارند.

ساختار workspace
================

به‌طور پیش‌فرض تمام workspaceها زیر ``~/Workspaces`` قرار دارند و نام هرکدام از
روی شناسهٔ مشتری ساخته می‌شود:

.. code-block:: text

   ~/Workspaces/
   └── workspace_<CUSTOMER_ID>/
       ├── moonsun.env
       ├── repositories/
       │   ├── customer-odoo/
       │   └── odoo -> /path/to/odoo
       └── odoo-ai/

برای مثال شناسهٔ ``auxico`` به مسیر زیر نگاشت می‌شود:

.. code-block:: text

   ~/Workspaces/workspace_auxico

اگر شناسه به فرمان داده نشود، فرمان‌های مدیریتی workspaceهای موجود را پیدا
می‌کنند. هنگامی که بیش از یک workspace وجود داشته باشد، فهرست تعاملی آن‌ها برای
انتخاب نمایش داده می‌شود. گزینهٔ ``--workspace-root`` محل پیش‌فرض را تغییر می‌دهد
و ``--workspace`` یک مسیر workspace مشخص را مستقیم انتخاب می‌کند.

تنظیمات مشترک
=============

ابتدا اطلاعات زیر را مشخص کنید:

``CUSTOMER_ID``
   شناسهٔ کوتاه مشتری، مانند ``auxico``.

``CUSTOMER_GIT``
   URL مخزن اصلی مشتری؛ برای مثال
   ``git@github.com:Auxico-Admin/Auxico.git``.

``WORKSPACE_ROOT``
   پوشهٔ والد workspaceها. مقدار پیش‌فرض ``$HOME/Workspaces`` است.

``CUSTOMER_WORKSPACE_GIT``
   URL مخزن workspace. اگر تنظیم نشود، به‌طور پیش‌فرض از الگوی
   ``git@github.com:MoonsunSoft/workspace_<CUSTOMER_ID>.git`` استفاده می‌شود.

``USER_ACCOUNT`` و ``USER_EMAIL``
   هویت Git که به مخزن workspace و submoduleها اختصاص می‌یابد. در نبود مقدار،
   ``customer-init`` هویت سراسری Git را می‌خواند.

``CUSTOM_KEY`` یا ``--ssh-key``
   مسیر کلید خصوصی SSH مخصوص این مشتری. در صورت خالی بودن، دستورهای Git بدون
   ``GIT_SSH_COMMAND`` و با تنظیمات عادی SSH اجرا می‌شوند.

``ODOO_SOURCE``
   مسیر نصب سورس Odoo که با symlink داخل پوشهٔ ``repositories`` قرار می‌گیرد.

مراحل معمول
===========

یک محیط جدید معمولاً به این ترتیب آماده می‌شود:

.. code-block:: bash

   customer-init \
       --customer-id auxico \
       --customer-git git@github.com:Auxico-Admin/Auxico.git \
       --workspace-git git@github.com:MoonsunSoft/workspace_auxico.git
   customer-config auxico
   customer-info auxico
   customer-shell auxico

پس از آماده شدن workspace، ``customer-pull`` برای دریافت تغییرات و
``customer-push`` برای ارسال commitها استفاده می‌شوند.

customer-init
=============

این دستور workspace مشتری را می‌سازد یا مخزن موجود را دوباره استفاده می‌کند.
همچنین ``repositories/customer-odoo`` و ``odoo-ai`` را فقط در صورت نبودن به
عنوان submodule اضافه می‌کند، symlink سورس Odoo را ایجاد می‌کند، هویت Git را تنظیم
می‌کند و محیط مجازی Python همراه با requirements نصب‌شدهٔ Odoo را آماده می‌کند.

مثال حداقلی:

.. code-block:: bash

   export CUSTOMER_ID=auxico
   export CUSTOMER_GIT=git@github.com:Auxico-Admin/Auxico.git
   customer-init

مثال با کلید SSH اختصاصی:

.. code-block:: bash

   customer-init \
       --customer-id auxico \
       --customer-git git@github.com:Auxico-Admin/Auxico.git \
       --ssh-key "$HOME/.ssh/id_customer_rsa" \
       --user-name "Moonsun User" \
       --user-email "user@example.com"

گزینه‌های اصلی عبارت‌اند از:

* ``--customer-id ID``
* ``--workspace-root PATH``
* ``--workspace-git URL``
* ``--customer-git URL``
* ``--ssh-key PATH``
* ``--user-name NAME`` و ``--user-email EMAIL``
* ``--odoo-source PATH``
* ``--odoo-ai-git URL`` و ``--odoo-ai-branch BRANCH``

``CUSTOM_KEY`` می‌تواند مسیر کلید را به صورت ``-i /path/to/key`` یا فقط مسیر
قرار دهد. اگر کلید تعریف نشده باشد، هیچ گزینهٔ SSH اضافی به Git داده نمی‌شود.
اجرای مجدد ``customer-init`` تکراری بودن عملیات را رعایت می‌کند و submoduleهای
ثبت‌شده را دوباره اضافه نمی‌کند.

customer-config
===============

این دستور فایل ``moonsun.env`` را در ریشهٔ workspace ایجاد می‌کند و آن را با
ویرایشگر باز می‌کند. اگر فایل وجود داشته باشد فقط ویرایش می‌شود.

.. code-block:: bash

   customer-config auxico
   customer-config --workspace /srv/workspaces/workspace_auxico
   customer-config auxico --editor code

ترتیب انتخاب ویرایشگر ``--editor``، سپس ``VISUAL``، سپس ``EDITOR`` و در نهایت
``nano`` یا ``vi`` است. اطلاعات مشتری باید به شکل متغیرهای Bash در این فایل ذخیره
شوند؛ برای مثال:

.. code-block:: bash

   export CUSTOMER_NAME="Auxico"
   export CUSTOMER_BRANCH="19.0"

customer-info
=============

این دستور ``moonsun.env`` را می‌خواند و شناسه و نام مشتری، مسیر workspace، شاخهٔ
فعلی، شاخه‌های remote و remoteهای Git را نمایش می‌دهد.

.. code-block:: bash

   customer-info auxico
   customer-info --workspace-root /srv/workspaces
   customer-info --workspace /srv/workspaces/workspace_auxico

بدون ورودی مشتری و با وجود تنها یک workspace، همان workspace انتخاب خودکار
می‌شود. با چند workspace، فهرست قابل انتخاب نمایش داده می‌شود. اگر
``moonsun.env`` وجود نداشته باشد، دستور با خطا پایان می‌یابد و اجرای
``customer-config`` را پیشنهاد می‌کند.

customer-shell
==============

این دستور یک shell محلی و تعاملی را داخل workspace باز می‌کند. مسیر اجرایی shell
به workspace تغییر می‌کند و فرایند فعلی با shell انتخاب‌شده جایگزین می‌شود؛ اتصال
SSH یا تغییر کاربر انجام نمی‌گیرد.

.. code-block:: bash

   customer-shell auxico
   customer-shell auxico --shell /bin/zsh
   customer-shell --workspace /srv/workspaces/workspace_auxico

ترتیب انتخاب shell مقدار ``--shell``، سپس ``CUSTOMER_SHELL``، سپس ``SHELL`` و در
نهایت ``/bin/bash`` است.

customer-pull
=============

این دستور ابتدا شاخهٔ جاری workspace را از remote دریافت می‌کند و سپس تمام
submoduleهای آن را به‌صورت بازگشتی مقداردهی و به revision ثبت‌شده در workspace
به‌روزرسانی می‌کند.

.. code-block:: bash

   customer-pull auxico
   customer-pull --workspace-root /srv/workspaces
   customer-pull --workspace /srv/workspaces/workspace_auxico

اگر هنوز در میان submoduleها کار commitنشده وجود دارد، وضعیت آن‌ها را پیش از pull
بررسی کنید تا تغییرات محلی یا checkoutها با عملیات Git تداخل نداشته باشند.

customer-push
=============

این دستور تغییرات workspace و gitlinkهای submodule را commit و سپس workspace و
commitهای لازم submoduleها را به remote می‌فرستد. برای خودکارسازی گزارش commit،
تگ، کلید تسک و پیام لازم است:

.. code-block:: bash

   customer-push auxico \
       --tag UP \
       --task MOON-123 \
       --message "Update customer modules"

تگ‌های معتبر ``FIX``، ``UP``، ``INIT`` و ``CP`` هستند و قالب پیام commit به این
صورت است:

.. code-block:: text

   [UP][MOON-123] Update customer modules

اگر این مقادیر ارسال نشوند، دستور آن‌ها را در ترمینال تعاملی می‌پرسد. تایید نهایی
push نیز فقط در ترمینال تعاملی انجام می‌شود.

``customer-push`` commitهای موجود در submoduleها را با
``--recurse-submodules=on-demand`` push می‌کند و سپس gitlink جدید را در workspace
ثبت می‌کند. تغییرات داخلی یک submodule باید پیش از اجرای این دستور داخل همان
submodule commit شده باشند؛ این دستور برای فایل‌های uncommitted داخل submodule
commit خودکار نمی‌سازد. اگر workspace تغییر جدیدی نداشته باشد، commit خالی ایجاد
نمی‌شود اما push همچنان انجام می‌شود.

خطاهای رایج
===========

``Customer workspace not found``
   شناسه یا مسیر واردشده با نام ``workspace_<CUSTOMER_ID>`` تطبیق ندارد. مقدار
   ``--workspace-root`` و نام پوشه را بررسی کنید.

``Customer workspace is not a Git repository``
   پوشهٔ workspace موجود است اما مخزن Git ندارد. ابتدا ``customer-init`` را اجرا
   کنید.

``Customer configuration not found``
   فایل ``moonsun.env`` هنوز ساخته نشده است. دستور ``customer-config CUSTOMER_ID``
   را اجرا کنید.

``No interactive terminal detected``
   ``customer-push`` برای وارد کردن جزئیات و تایید نیاز به ترمینال واقعی دارد. آن
   را از shell تعاملی یا بعد از ``customer-shell`` اجرا کنید.

``customer-common`` یک فایل داخلی برای توابع مشترک است و مستقیماً به‌عنوان
دستور کاربری اجرا نمی‌شود.
