"""Writes new drafts with Claude. Review them, then move the good ones into posts/."""
import datetime, os, pathlib, re
import anthropic

COUNT = int(os.getenv("POSTS_PER_DAY") or "10")
client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
topics_file = pathlib.Path("topics.txt")
topics = [t.strip() for t in topics_file.read_text(encoding="utf-8").splitlines() if t.strip()]

done = 0
for topic in topics[:COUNT]:
    reply = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=4000,
        system=("You write for an entertainment blog. Write an original, useful post of 600-800 words "
                "in Markdown. First line is '# Title'. Give practical advice and concrete examples. "
                "Do not invent news, quotes, ratings, dates or facts about real people. "
                "Do not reproduce lyrics or other copyrighted text."),
        messages=[{"role": "user", "content": f"Topic: {topic}"}],
    )
    text = "".join(b.text for b in reply.content if b.type == "text").strip()
    if reply.stop_reason != "end_turn" or not text.startswith("# "):
        print("Skipped:", topic)
        continue
    slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")[:60] or "post"
    pathlib.Path("drafts").mkdir(exist_ok=True)
    pathlib.Path(f"drafts/{datetime.date.today()}-{slug}.md").write_text(text, encoding="utf-8")
    topics.remove(topic)
    done += 1

topics_file.write_text("\n".join(topics) + "\n", encoding="utf-8")
print(f"{done} drafts written, {len(topics)} topics left")
