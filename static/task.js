let page = 1;

document.getElementById("questions").innerHTML = document.getElementById("questions").textContent.replaceAll("\n", "<br>");

function delist(old)
{
    document.getElementById(old).hidden = true;
    document.getElementById("btn" + old).classList.remove("picked");
}

function moveTo(point)
{
    if (typeof(point) == "string") {
        delist(page)

        if (point == "up") {
            if (page >= 6) return "cheat";
            page++;
        } else if (point == "down") {
            if (page <= 1) return cheat
            page--;
        }
    } else if (typeof(page) == "number") {
        delist(page);
        page = point;
    }

    document.getElementById(page).hidden = false;
    document.getElementById("btn" + page).classList.add("picked");
}