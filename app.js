document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("year").textContent = new Date().getFullYear();

  const bookGrid = document.getElementById("bookGrid");
  const categoryFilters = document.getElementById("categoryFilters");
  const searchInput = document.getElementById("searchInput");
  const resultsCount = document.getElementById("resultsCount");
  const lastUpdated = document.getElementById("lastUpdated");

  const modal = document.getElementById("bookModal");
  const closeModal = document.getElementById("closeModal");

  let allBooks = [];
  let activeCategory = "All";
  let searchQuery = "";

  const escapeHtml = (value) => String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");

  function coverSrc(book) {
    const numericId = Number(String(book.id).replace(/\D/g, ""));
    if (numericId >= 11) {
      return `images/books/book-${String(numericId).padStart(3, "0")}.JPEG`;
    }
    return `images/books/book-${String(numericId).padStart(3, "0")}.jpg`;
  }

  async function initCatalog() {
    try {
      const response = await fetch("Books.json");
      if (!response.ok) throw new Error("Could not load Books.json");
      const data = await response.json();

      allBooks = (data.books || []).filter((book) => book.available !== false);

      if (data.catalog_updated) {
        lastUpdated.textContent = `Catalog updated: ${data.catalog_updated}`;
      }

      buildCategoryPills(allBooks);
      renderBooks();
    } catch (error) {
      bookGrid.innerHTML = `<p>Unable to load the book catalog right now. Please verify <code>Books.json</code> is in the root directory.</p>`;
      console.error(error);
    }
  }

  function buildCategoryPills(books) {
    const categories = new Set(["All"]);
    books.forEach((book) => {
      const cat = book.category && book.category.trim() ? book.category.trim() : "General";
      categories.add(cat);
    });

    categoryFilters.innerHTML = "";
    categories.forEach((category) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `pill ${category === activeCategory ? "active" : ""}`;
      btn.textContent = category;
      btn.addEventListener("click", () => {
        activeCategory = category;
        document.querySelectorAll(".pill").forEach((pill) => pill.classList.remove("active"));
        btn.classList.add("active");
        renderBooks();
      });
      categoryFilters.appendChild(btn);
    });
  }

  function renderBooks() {
    const filtered = allBooks.filter((book) => {
      const cat = book.category && book.category.trim() ? book.category.trim() : "General";
      const matchesCategory = activeCategory === "All" || cat === activeCategory;

      const haystack = `${book.title} ${book.description} ${cat} ${book.asin}`.toLowerCase();
      const matchesSearch = haystack.includes(searchQuery.toLowerCase());

      return matchesCategory && matchesSearch;
    });

    resultsCount.textContent = `Showing ${filtered.length} of ${allBooks.length} books`;
    bookGrid.innerHTML = "";

    if (filtered.length === 0) {
      bookGrid.innerHTML = `<p>No books matched your filter. Try clearing your search or selecting "All".</p>`;
      return;
    }

    filtered.forEach((book) => {
      const cat = book.category && book.category.trim() ? book.category.trim() : "General";
      const card = document.createElement("article");
      card.className = "book-card";

      const formatsHtml =
        Array.isArray(book.format) && book.format.length > 0
          ? `<div class="format-tags" aria-label="Formats">${book.format.map((format) => `<span class="format-tag">${escapeHtml(format)}</span>`).join(" ")}</div>`
          : "";

      const keywordsHtml =
        Array.isArray(book.keywords) && book.keywords.length > 0
          ? `<ul class="format-tags" aria-label="Keywords" style="list-style:none;">${book.keywords.map((kw, idx) => `<li class="format-tag">${escapeHtml(kw)}${idx < book.keywords.length - 1 ? '<span class="sr-only">,</span>' : ""}</li>`).join(" ")}</ul>`
          : "";

      card.innerHTML = `
        <div class="cover-wrap" data-id="${escapeHtml(book.id)}">
          <img
            src="${escapeHtml(coverSrc(book))}"
            alt="${escapeHtml(book.cover_image_alt || book.title)}"
            loading="lazy"
            onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';"
          />
          <div class="cover-fallback" style="display:none;">
            <span>${escapeHtml(book.title)}</span>
          </div>
        </div>
        <div class="card-body">
          <span class="badge">${escapeHtml(cat)}</span>
          <h2 class="card-title">${escapeHtml(book.title)}</h2>
          <p class="card-desc">${escapeHtml(book.description)}</p>
          ${formatsHtml}
          ${keywordsHtml}
          <div class="card-actions">
            <button type="button" class="btn btn-outline details-btn" data-id="${escapeHtml(book.id)}">Details</button>
            <a href="${escapeHtml(book.amazon_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-primary">Amazon</a>
          </div>
        </div>
      `;

      card.querySelector(".cover-wrap").addEventListener("click", () => openBookModal(book));
      card.querySelector(".details-btn").addEventListener("click", () => openBookModal(book));
      bookGrid.appendChild(card);
    });
  }

  function openBookModal(book) {
    const cat = book.category && book.category.trim() ? book.category.trim() : "General";
    document.getElementById("modalCategory").textContent = cat;
    document.getElementById("modalTitle").textContent = book.title;
    document.getElementById("modalAuthor").textContent = `By ${book.author}`;
    document.getElementById("modalDesc").textContent = book.description;
    document.getElementById("modalAmazonLink").href = book.amazon_url;

    const modalImg = document.getElementById("modalImg");
    modalImg.src = coverSrc(book);
    modalImg.alt = book.cover_image_alt || book.title;

    const formats = Array.isArray(book.format) && book.format.length ? book.format.join(", ") : "Available on Amazon";
    document.getElementById("modalMeta").innerHTML = `
      <div><strong>Format:</strong> ${escapeHtml(formats)}</div>
      <div><strong>ASIN:</strong> ${escapeHtml(book.asin)}</div>
      <div><strong>Language:</strong> ${escapeHtml(book.language || "English")}</div>
    `;

    modal.showModal();
  }

  closeModal.addEventListener("click", () => modal.close());
  modal.addEventListener("click", (event) => {
    if (event.target === modal) modal.close();
  });

  searchInput.addEventListener("input", (event) => {
    searchQuery = event.target.value.trim();
    renderBooks();
  });

  initCatalog();
});
