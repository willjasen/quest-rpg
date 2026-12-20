const topic = new URLSearchParams(location.search).get("topic");

function renderPost(post) {
    const article = document.createElement("article");
    article.className = "topic-post";
    article.id = post.href.split("#")[1];
    const header = document.createElement("header");
    const link = document.createElement("a");
    link.href = post.href;
    link.textContent = post.date || "Link to post";
    header.append(post.author, " · ", link);
    const body = document.createElement("p");
    body.className = "post";
    body.textContent = post.body;
    article.append(header, body);
    return article;
}

if (topic) {
    const main = document.querySelector("main");
    main.textContent = "Loading discussion…";
    try {
        const response = await fetch("/forum/posts.json");
        if (!response.ok) throw new Error(response.status);
        const posts = (await response.json()).filter(post =>
            post.href.startsWith("/forum/?topic=" + topic + "#"));
        if (posts.length) {
            document.title = posts[0].title + " · Quest Online forum archive";
            const heading = document.createElement("h1");
            heading.textContent = posts[0].title;
            main.replaceChildren(heading, ...posts.map(renderPost));
            // The browser can resolve the fragment before the saved replies arrive.
            if (document.getElementById(location.hash.slice(1))) {
                location.replace(location.hash);
            }
        } else {
            main.textContent = "This topic is missing from the saved archive.";
        }
    } catch (error) {
        console.error("The saved topic could not be rendered.", error);
        main.textContent = "The saved posts could not be loaded. Refresh to try again.";
    }
}
