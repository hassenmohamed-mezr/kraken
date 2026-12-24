# Kraken

A conversational layer on top of an ERP system. The user states what they want in Egyptian Arabic or English. Kraken runs a permitted, deterministic tool, and shows a preview before it changes anything.

**Status:** foundation. The structure, the permission rules and the first Odoo connection exist. The web chat runs on invented answers. The agent and the tools are not built yet.

**أول مرة هنا؟** امشي على [تشغيل المشروع](#تشغيل-المشروع)، وبعدها اقرا [دليل GitHub](docs/github-guide-ar.md) قبل ما ترفع أي شغل.

## Documents

| Document | Answers |
| --- | --- |
| [Requirements (SRS)](docs/1-requirements-srs.pdf) | What the system must do |
| [Design (SDS)](docs/2-design-sds.pdf) | How it is built |
| [Test and evaluation plan](docs/3-test-and-evaluation-plan.pdf) | How we prove that it works |
| [GitHub guide (Arabic)](docs/github-guide-ar.md) | How the team works on this repository |

## Structure

| Folder | Contents | Team |
| --- | --- | --- |
| `apps/head` | Session gate, router, agent, LLM gateway | AI |
| `apps/tools` | MCP tools, write coordinator, audit | AI |
| `apps/web` | Chat interface | Leader |
| `packages/adapters` | Odoo and mock adapters | AI |
| `packages/contracts` | Shared permissions and error codes | Both, changed only with the leader |
| `odoo/addons/kraken_bridge` | Odoo module used by Kraken | ERP |
| `eval` | Request set and experiment | Both |
| `infra` | Docker files | Leader |

## تشغيل المشروع

الخطوات لويندوز، من PowerShell. على Mac أو Linux الأوامر واحدة، بس استخدم `cp` بدل `copy`.

### 1. ثبّت البرامج (مرة واحدة)

| البرنامج | ليه |
| --- | --- |
| [Git](https://git-scm.com/downloads) | ينزّل الكود ويرفع شغلك |
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | يشغّل Odoo وكراكان وقواعد البيانات بنفس النسخ على كل الأجهزة |

وإنت بتثبّت Docker اختار **Per-user installation** وتحتها **WSL 2**، واعمل Restart لو طلب.

بعد التثبيت افتح **Docker Desktop** واستنى لحد ما يكتب **Engine running**. لازم يفضل مفتوح طول ما إنت شغال. تقدر تتخطى تسجيل الدخول.

اتأكد إن كله تمام:

```powershell
git --version
docker --version
docker info
```

### 2. نزّل المشروع (مرة واحدة)

```powershell
git clone https://github.com/hassenmohamed-mezr/kraken.git
cd kraken
copy .env.example .env
notepad .env
```

غيّر الباسوردين في `.env` واحفظ. استخدم حروف وأرقام إنجليزي بس. الملف ده على جهازك إنت، ومبيترفعش على GitHub.

> غيّر الباسوردات **قبل** أول تشغيل. قاعدة البيانات بتحفظ الباسورد أول مرة، ولو غيرته بعدها مش هتعرف تدخل.

### 3. شغّل

```powershell
docker compose --env-file .env -f infra/compose.yaml up -d --build
```

أول مرة بتاخد وقت لأنها بتنزّل Odoo وقواعد البيانات. بعدها افتح:

| الصفحة | العنوان |
| --- | --- |
| واجهة كراكان | http://localhost:3000 |
| Odoo | http://localhost:8069 |

في الواجهة، كل دراع بينوّر لما القطعة بتاعته تشتغل بجد. المفروض تلاقي الواجهة والراس والأدوات وOdoo منورين.

### 4. الأوامر اليومية

نفّذها من جوه فولدر `kraken`:

```powershell
# تشغيل، أو تحديث بعد تغيير في كود Python
docker compose --env-file .env -f infra/compose.yaml up -d --build

# مين شغال؟
docker compose --env-file .env -f infra/compose.yaml ps

# رسايل خدمة معينة، زي odoo أو head أو tools
docker compose --env-file .env -f infra/compose.yaml logs --tail 50 odoo

# إيقاف، والبيانات بتفضل محفوظة
docker compose --env-file .env -f infra/compose.yaml down
```

ملفات `apps/web` مش محتاجة أمر: احفظ الملف واعمل Refresh للصفحة.

> ⚠️ `down -v` بتمسح كل بيانات Odoo وكراكان من جهازك. متستخدمهاش غير لو عايز تبدأ من الصفر.

### 5. جهّز Odoo (فريق الـ ERP)

1. افتح http://localhost:8069 واعمل قاعدة بيانات اسمها `kraken`. احفظ الـ Master Password اللي هيظهرلك.
2. فعّل **Developer mode** من Settings، ومن **Apps** اضغط **Update Apps List**.
3. شيل فلتر Apps من البحث، ودوّر على **Kraken Bridge** وثبّته. هيثبّت معاه المبيعات والمشتريات والمخزون.
4. اعمل مستخدم بصلاحية مبيعات، وادخل بحسابه، واعمل API key من إعدادات الأمان بتاعته.
5. اتأكد إن المفتاح شغال (محتاج [Python](https://www.python.org/downloads/)):

```powershell
python scripts/check_odoo.py --db kraken --key THE_KEY
```

لازم يطبع اسم المستخدم ده، مش اسم الـ admin.

### لو ظهر خطأ

| الرسالة | الحل |
| --- | --- |
| `failed to connect to the docker API` | Docker Desktop مش شغال. افتحه واستنى **Engine running** |
| `Copy .env.example to .env first` | ملف `.env` ناقص، أو نسيت `--env-file .env` في الأمر |
| `port is already allocated` | برنامج تاني شغال على نفس الرقم. اقفله وجرب تاني |
| WSL ناقص أو قديم | افتح PowerShell كـ Administrator ونفّذ `wsl --install --no-distribution` أو `wsl --update`، وبعدين Restart |
| `password authentication failed` | الباسورد في `.env` اتغير بعد أول تشغيل. رجّعه زي ما كان |
| الصفحة فتحت بس دراع مطفي | شوف رسايل الخدمة دي بأمر `logs` |

## Run the tests

Install [uv](https://docs.astral.sh/uv/), then:

```bash
uv sync
uv run pytest
uv run ruff check .
```
