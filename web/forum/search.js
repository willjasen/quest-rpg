const input = document.querySelector("input[name=q]");
const query = new URLSearchParams(location.search).get("q") || input.value;
input.value = query;
const status = document.querySelector('[role="status"]');
const list = document.querySelector("#results");

function excerpt(body) {
    const position = body.toLowerCase().indexOf(query.toLowerCase());
    const start = Math.max(0, position - 70);
    const end = start + 240;
    return (start ? "…" : "") + body.slice(start, end) + (body.length > end ? "…" : "");
}

if (query) try {
    const { default: search } = await import("/forum/docfind.js");
    const [ranked, documents] = await Promise.all([
        search(query, 50),
        fetch("/forum/posts.json").then(response => response.json())
    ]);
    const literal = documents.filter(post => post.body.toLowerCase().includes(query.toLowerCase())).slice(0, 50);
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
