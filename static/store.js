const colors = [
    "#e8efff",
    "#ffecdd",
    "#e1f3ed",
    "#efe8fc",
    "#ffefdf",
    "#e3f4ef",
    "#f6e7e6",
    "#e3edff"
];

const response = await fetch("/api/products");

if (!response.ok) {
    throw new Error("Ürünler yüklenemedi");
}

const data = await response.json();

const products = data.map((product, index) => [
    product.name,
    product.category,
    product.price,
    product.image.replace(".svg", ""),
    colors[index % colors.length]
]);
const el = id => document.getElementById(id)
const money = n => n.toLocaleString("tr-TR")+" ₺"
const lower = s => s.toLocaleLowerCase("tr-TR")
let cart = {};

async function loadCart() {

    const response = await fetch("/api/cart");

    if (response.status === 401) {
        cart = {};
        render();
        return;
    }

    if (!response.ok) {
        console.error("Sepet yüklenemedi");
        return;
    }

    const items = await response.json();

    cart = {};

    items.forEach(item => {
        const index = data.findIndex(
            product => product.id === item.product_id
        );

        if (index !== -1) {
            cart[index] = item.quantity;
        }
    });

    render();
}
let likes = new Set();

async function loadFavorites() {

    const response = await fetch("/api/favorites");

    if (response.status === 401) {
        likes.clear();
        render();
        return;
    }

    if (!response.ok) return;

    const items = await response.json();

    likes.clear();

    items.forEach(productId => {

        const index = data.findIndex(
            product => product.id === productId
        );

        if (index !== -1) {
            likes.add(index);
        }
    });

    render();
}
let category="Tümü", favorites=false
const categories=["Tümü", ...new Set(products.map(p=>p[1]))]
function render(){
  el("categories").innerHTML=categories.map(c=>
    `<button aria-pressed="${!favorites && category===c}">${c}</button>`).join("")
  el("likes").setAttribute("aria-pressed",favorites)
  el("bag").textContent="Sepetim · "+Object.values(cart).reduce((a,b)=>a+b,0)
  el("heading").textContent=favorites?"Favorilerim":category==="Tümü"?"Öne çıkanlar":category
  let cards=[]
  products.forEach(([name,cat,price,file,bg],i)=>{
    if(favorites && !likes.has(i)) return
    if(category!=="Tümü" && cat!==category) return
    if(!lower(name+" "+cat).includes(lower(el("search").value.trim()))) return
    cards.push(`<article>
      <button class="picture" style="background:${bg}" data-detail="${i}"><img src="/static/${file}.svg" alt="${name}"></button>
      <button class="heart" aria-label="Favori: ${name}" aria-pressed="${likes.has(i)}" data-like="${i}">${likes.has(i)?"♥":"♡"}</button>
      <div class="info"><small>${cat}</small><h3>${name}</h3>
      <div class="row"><b>${money(price)}</b><button class="add" aria-label="Sepete ekle: ${name}" data-add="${i}">+</button></div></div>
    </article>`)
  })
  el("count").textContent=cards.length+" ürün"
  el("grid").innerHTML=cards.join("") || "<p>Ürün bulunamadı.</p>"
}
function show(html){
  el("content").innerHTML=html
  if(!el("panel").open) el("panel").showModal()
}
function detail(i){
        fetch("/api/view", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            product_id: data[i].id
        })
    }).then(response => {
    if (response.ok) {
        updateRecommendations();
    } else if (response.status !== 401) {
        console.error("Görüntüleme kaydedilemedi");
    }
})
.catch(error => {
        console.error(error);
    });
  const [name,cat,price,file]=products[i]
  show(`<h2>${name}</h2><img src="/static/${file}.svg" alt="${name}">
    <div class="row"><b>${money(price)}</b><button class="add" data-add="${i}">Sepete ekle</button></div>`)
}
function basket(){
  let total=0, rows=""
  for(const [i,n] of Object.entries(cart)){
    const [name,,price]=products[i]
    total+=price*n
    rows+=`<div class="row"><span>${name}<br>${n} × ${money(price)}</span>
      <button data-minus="${i}">Bir adet çıkar</button></div>`
  }
  show("<h2>Sepetim</h2>"+(rows?rows+"<b>Toplam: "+money(total)+"</b>":"Sepetin boş."))
}
el("categories").onclick=e=>{
  if(e.target.tagName!=="BUTTON") return
  category=e.target.textContent
  favorites=false
  el("search").value=""
  render()
}
el("likes").onclick=()=>{favorites=!favorites; category="Tümü"; el("search").value=""; render()}
el("search").oninput=()=>{favorites=false; category="Tümü"; render()}
el("bag").onclick=basket
el("discover").onclick=()=>detail(0)
document.addEventListener("click",e=>{
  const d=e.target.closest("button")?.dataset
  if(!d) return
  if("detail" in d) detail(d.detail)
  if ("like" in d) {

    const i = Number(d.like);
    const productId = data[i].id;

    const url = likes.has(i)
        ? "/api/favorites/remove"
        : "/api/favorites/add";

    updateFavorite(url, productId);
}
    
 if ("add" in d || "minus" in d) {

    const i = Number(d.add ?? d.minus);
    const productId = data[i].id;

    const url = "add" in d
        ? "/api/cart/add"
        : "/api/cart/remove";

    updateCart(url, productId);
}
})
render()
const authModal = document.getElementById("authModal");
const accountBtn = document.getElementById("accountBtn");
const closeAuth = document.getElementById("closeAuth");

accountBtn.addEventListener("click", async () => {

    const response = await fetch("/api/me");
    const user = await response.json();

    if (user.logged_in) {

        const confirmLogout = confirm(
            "Çıkış yapmak istediğinize emin misiniz?"
        );

        if (confirmLogout) {

            await fetch("/api/logout", {
                method: "POST"
            });
            cart = {};
            likes.clear();
            render();

            accountBtn.textContent = "Giriş Yap";
        }

    } else {
        authMessage.textContent = "";
        authModal.showModal();
    }
});

closeAuth.addEventListener("click", () => {
    authModal.close();
});


    let isRegister = false;

const switchAuth = document.getElementById("switchAuth");
const authTitle = document.getElementById("authTitle");
const fullName = document.getElementById("fullName");
const submitAuth = document.getElementById("submitAuth");

switchAuth.addEventListener("click", () => {

    isRegister = !isRegister;

    fullName.hidden = !isRegister;
    fullName.required = isRegister;

    authTitle.textContent = isRegister
        ? "Kayıt Ol"
        : "Giriş Yap";

    submitAuth.textContent = isRegister
        ? "Kayıt Ol"
        : "Giriş Yap";

    switchAuth.textContent = isRegister
        ? "Zaten hesabın var mı? Giriş Yap"
        : "Hesabın yok mu? Kayıt Ol";

});
const authForm = document.getElementById("authForm");
const authMessage = document.getElementById("authMessage");

authForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    const data = {
        full_name: fullName.value,
        email: document.getElementById("email").value,
        password: document.getElementById("password").value
    };

    const url = isRegister
        ? "/api/register"
        : "/api/login";

    try {
        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        authMessage.textContent = result.message;

        if (result.success) {

            authMessage.style.color = "green";

            if (isRegister) {
                switchAuth.click();
                authForm.reset();
            } else {
                accountBtn.textContent = result.user.full_name;
                await loadCart();
                await loadFavorites();
                await updateRecommendations();
                authForm.reset();

                setTimeout(() => {
                    authModal.close();
                }, 800);
            }

        } else {
            authMessage.style.color = "red";
        }

    } catch (error) {
        authMessage.textContent = "Bağlantı hatası!";
    }
});
async function checkLogin() {

    const response = await fetch("/api/me");
    const user = await response.json();

    if (user.logged_in) {
        accountBtn.textContent = user.full_name;
    } else {
        accountBtn.textContent = "Giriş Yap";
    }
}

checkLogin();
loadCart();
async function updateCart(url, productId) {

    try {

        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                product_id: productId
            })
        });

        if (response.status === 401) {
            alert("Lütfen giriş yapınız!");
            return;
        }

        if (!response.ok) {
            alert("Bir hata oluştu!");
            return;
        }

        await loadCart();
        basket();
        updateRecommendations();
    } catch (error) {

        console.error(error);
        alert("Bağlantı hatası!");

    }
}
async function updateFavorite(url, productId) {

    try {

        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                product_id: productId
            })
        });

        if (response.status === 401) {
            alert("Lütfen giriş yapınız!");
            return;
        }

        if (!response.ok) {
            alert("Bir hata oluştu!");
            return;
        }

        await loadFavorites();
        updateRecommendations();

    } catch (error) {
        alert("Bağlantı hatası!");
    }
}

loadFavorites();
async function loadRecommendations() {
    const section = document.getElementById("aiSection");
    const grid = document.getElementById("aiProducts");

    section.hidden = true;
    grid.replaceChildren();

    try {
        const response = await fetch("/api/recommendations", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Recommendations failed");
        }

        const items = await response.json();

        for (const item of items) {
            const index = data.findIndex(p => p.id === item.id);

            if (index === -1) continue;

            const card = document.createElement("button");
            card.type = "button";
            card.className = "ai-card";
            card.dataset.detail = String(index);

            const img = document.createElement("img");
            img.src = "/static/" + encodeURIComponent(item.image);
            img.alt = item.name;

            const title = document.createElement("h3");
            title.textContent = item.name;

            const price = document.createElement("b");
            price.textContent = money(item.price);

            card.append(img, title, price);
            grid.append(card);
        }

        section.hidden = grid.childElementCount === 0;

    } catch (error) {
        console.error(error);
    }
}

loadRecommendations();
const aiSection = document.getElementById("aiSection");
const hero = document.querySelector(".hero");

if (aiSection && hero) {
    hero.insertAdjacentElement("afterend", aiSection);
}async function updateRecommendations() {
    try {
        const response = await fetch(
            "/api/recommendations/update",
            {
                method: "POST"
            }
        );

        if (!response.ok) return;

        await loadRecommendations();

        console.log("AI recommendations updated");

    } catch (error) {
        console.error("AI update failed:", error);
    }
}