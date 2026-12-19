const query = document.querySelector("input[name=q]").value;
const status = document.querySelector('[role="status"]');
const list = document.querySelector("#results");

function excerpt(body) {
    const position = body.toLowerCase().indexOf(query.toLowerCase());
    const start = Math.max(0, position - 70);
    const end = start + 240;
    return (start ? "…" : "") + body.slice(start, end) + (body.length > end ? "…" : "");
}

try {
    const { default: search } = await import("/forum/docfind.js");
    const [ranked, literal] = await Promise.all([
        search(query, 50),
        fetch("/forum/literal?q=" + encodeURIComponent(query)).then(response => response.json())
    ]);
    const combined = new Map();
    for (const post of [...ranked, ...literal]) {
        combined.set(post.href, post);
    }
    const matches = [...combined.values()].slice(0, 50);
    for (const post of matches) {
        const item = document.createElement("li");
        const link = document.createElement("a");
        link.href = post.href;
        link.textContent = post.title;
        item.append(link, document.createElement("br"), excerpt(post.body));
        list.append(item);
    }
    status.textContent = matches.length
        ? "Showing " + matches.length + " post results (up to 50)."
        : "No matching posts found.";
} catch (error) {
    status.textContent = "Post search is unavailable. You can still browse matching topics below.";
    console.error(error);
}
