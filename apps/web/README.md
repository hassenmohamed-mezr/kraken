# Web chat

Plain HTML, CSS and JavaScript, with no build step. Edit a file, refresh the page, and the change appears.

| File | Contents |
| --- | --- |
| `index.html` | The page and the drawing of Kraken |
| `styles.css` | The look. Each mask is one block of colours at the top |
| `app.js` | The pieces, the chat and the mask button |
| `nginx.conf` | Serves the page and forwards `/api` to head |

Open it at http://localhost:3000 after starting Docker.

**The pieces are real checks.** A piece lights up when `GET /api/pieces` reports that part as working. When the adapter or the agent is built, replace its `False` in `apps/head/kraken_head/main.py` with a real check.

**The answers are not real yet.** They come from `apps/head/kraken_head/demo.py` until the agent replaces it. The account menu is also for the demo only; the real role will come from the session.

The font is Alexandria, under the SIL Open Font License (`fonts/LICENSE`).
