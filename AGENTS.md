# Agent Operational Guidelines (AGENTS.md)

## System Architecture

This is a **full-stack TypeScript/Python monorepo** for automating PowerPoint generation (autoppt).

### Project Structure
```
/home/joshua/aaRepos/autoppt/
├── client/                 # Next.js 15 (React 19) frontend
│   ├── src/
│   │   ├── app/            # App Router pages
│   │   │   ├── (default)/  # Main layout group
│   │   │   │   ├── _members/    # Member management pages
│   │   │   │   │   ├── _components/
│   │   │   │   │   │   ├── table/    # DataTable components
│   │   │   │   │   ├── layout.tsx
│   │   │   │   │   └── page.tsx
│   │   │   │   ├── ppt/           # PPT generation page
│   │   │   │   │   ├── _components/
│   │   │   │   ├── layout.tsx
│   │   │   │   └── page.tsx
│   │   ├── components/
│   │   │   ├── ui/                # shadcn/ui components
│   │   │   └── app-sidebar.tsx    # App sidebar layout
│   │   ├── hooks/
│   │   └── lib/
│   │       └── utils.ts           # `cn()` utility (clsx + tailwind-merge)
│   └── package.json
├── server/                 # FastAPI (Python) backend
│   ├── app/
│   │   ├── main.py              # FastAPI app entry, includes routers
│   │   ├── database.py          # SQLModel + PostgreSQL session
│   │   ├── models/              # SQLModel schemas
│   │   │   ├── member.py        # Member, MemberCreate, MemberUpdate, MemberPublic
│   │   │   └── marriage.py      # Marriage, MarriageCreate, MarriageUpdate, MarriagePublic
│   │   ├── routers/             # REST API endpoints
│   │   │   ├── members.py       # CRUD /members
│   │   │   ├── marriages.py     # CRUD /marriages (composite key: husband_id + wife_id)
│   │   │   └── ppts.py          # PPT generation endpoints
│   │   └── services/
│   │       ├── Member.py        # MemberService (queries, filtering)
│   │       ├── Marriage.py      # MarriageService (queries, validation)
│   │       └── pptslider/       # PowerPoint generation engine
│   │           ├── main.py      # Slider, BibleSlider classes
│   │           ├── slide.py     # Slide subclasses (Birthday, Wedding, Bible, etc.)
│   │           ├── assets/      # Background images
│   │           └── books_json/  # 66 Bible book JSON files
│   └── alembic/               # Database migrations
└── docker-compose.yml        # PostgreSQL + backend + frontend
```

### Communication Pattern
- **Client → Server**: REST API via `fetch()` to `process.env.NEXT_PUBLIC_API_URL`
- **Server**: FastAPI with SQLModel (SQLAlchemy) + PostgreSQL
- **PPT Generation**: Server-side only (`python-pptx` library), returned as `StreamingResponse`

### Key API Endpoints
| Router | Endpoints |
|--------|-----------|
| `/members` | `GET /`, `POST /`, `GET /{id}`, `PATCH /{id}`, `DELETE /{id}` |
| `/marriages` | `GET /`, `POST /`, `PATCH /`, `DELETE /` (composite key) |
| `/ppts` | `GET /download_ppt?date1&date2&flower_sponsor`, `GET /download_bible_ppt?book` |

### Core Abstractions (God Nodes from Graph)
1. **`cn()`** (client/src/lib/utils.ts) — 90 edges — used by ALL UI components for className merging
2. **`Slide`** (server/app/services/pptslider/slide.py) — 28 edges — base class for all slide types
3. **`Member` / `Marriage`** — SQLModel entities shared across routers & services
4. **`Slider()` / `BibleSlider()`** — PPT generation entry points (called from `/ppts` router)

### Slide Types (server/app/services/pptslider/slide.py)
- `MonthSlide`, `BirthdaySlide`, `WeddingAnnivSlide`, `FlowerSlide`
- `UpcomingE`, `Visitors`
- `BibleMainTitleSlide`, `BibleChapterTitleSlide`, `BibleSlide`, `BibleEndSlide`

### Data Flow: PPT Generation
```
Client (ppt page) → GET /ppts/download_ppt?date1&date2&flower_sponsor
    → ppts.py:download_ppt()
        → MemberService.get_members_by_month()
        → MarriageService.get_marriages_by_month()
        → Slider(celebs_by_month, annivs_by_month, flower_sponsor, date1, date2)
            → Slide subclasses generate slides
            → python-pptx Presentation → BytesIO → StreamingResponse
```

### Frontend Stack
- **Framework**: Next.js 15 (App Router, React 19)
- **UI**: shadcn/ui (Radix UI + Tailwind CSS)
- **State**: Server Components + `fetch()` (no client state management)
- **Components**: DataTable (TanStack Table), Sidebar, Calendar, Sheet, DropdownMenu

### Backend Stack
- **Framework**: FastAPI
- **ORM**: SQLModel (SQLAlchemy + Pydantic)
- **DB**: PostgreSQL (via docker-compose)
- **Migrations**: Alembic
- **PPT**: python-pptx

---

## Knowledge Graph (`graphify`)

This project maintains an AST knowledge graph at `graphify-out/`.

- **Before Writing Code (Implementation & Planning)**: Run `graphify query "<feature or file>"` to map dependencies, affected routes, and existing patterns before making changes.
- **Finding Reference Features**: Run `graphify query "similar feature to <X>"` or `graphify explain "<concept>"` to locate fully implemented reference patterns.
- **Trace Relationships**: Run `graphify path "<SourceFile>" "<TargetFile>"` to inspect middleware chains, service calls, or Prisma model usages.
- **Codebase Questions**: Run `graphify query "<question>"` or check `graphify-out/wiki/index.md` for navigation.
- **Post-Modification**: Always run `graphify update .` immediately after adding, editing, or deleting code (AST-only, fast, zero API cost).