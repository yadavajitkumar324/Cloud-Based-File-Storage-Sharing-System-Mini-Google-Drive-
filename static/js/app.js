(function () {
    const dropZone = document.getElementById("dropZone");
    const fileInput = document.getElementById("fileInput");
    const uploadForm = document.getElementById("uploadForm");
    const uploadStatus = document.getElementById("uploadStatus");
    const searchInput = document.getElementById("fileSearch");
    const filesTable = document.getElementById("filesTable");
    const sidebar = document.getElementById("sidebar");
    const sidebarToggle = document.getElementById("sidebarToggle");
    const sidebarBackdrop = document.getElementById("sidebarBackdrop");
    const shareModalEl = document.getElementById("shareModal");
    const generateShareBtn = document.getElementById("generateShareBtn");
    const shareExpiry = document.getElementById("shareExpiry");
    const shareResult = document.getElementById("shareResult");

    if (!dropZone || !fileInput || !uploadForm || !filesTable) {
        return;
    }

    let activeShareFileId = null;
    const shareModal = shareModalEl ? new bootstrap.Modal(shareModalEl) : null;

    function setFileIcon(element, filename) {
        const lower = filename.toLowerCase();
        let icon = "bi-file-earmark";
        let typeClass = "";

        if (/\.(png|jpg|jpeg|gif|webp|svg)$/.test(lower)) {
            icon = "bi-file-earmark-image";
            typeClass = "type-image";
        } else if (/\.(pdf)$/.test(lower)) {
            icon = "bi-file-earmark-pdf";
            typeClass = "type-pdf";
        } else if (/\.(csv|xls|xlsx)$/.test(lower)) {
            icon = "bi-file-earmark-spreadsheet";
            typeClass = "type-sheet";
        } else if (/\.(zip|rar|7z|tar|gz)$/.test(lower)) {
            icon = "bi-file-earmark-zip";
            typeClass = "type-archive";
        } else if (/\.(doc|docx|txt|md)$/.test(lower)) {
            icon = "bi-file-earmark-text";
            typeClass = "type-doc";
        }

        element.className = `file-icon ${typeClass}`.trim();
        element.innerHTML = `<i class="bi ${icon}"></i>`;
    }

    document.querySelectorAll(".file-icon[data-filename]").forEach((iconEl) => {
        setFileIcon(iconEl, iconEl.dataset.filename || "");
    });

    ["dragenter", "dragover"].forEach((eventName) => {
        dropZone.addEventListener(eventName, (event) => {
            event.preventDefault();
            dropZone.classList.add("drag-active");
        });
    });

    ["dragleave", "drop"].forEach((eventName) => {
        dropZone.addEventListener(eventName, (event) => {
            event.preventDefault();
            dropZone.classList.remove("drag-active");
        });
    });

    dropZone.addEventListener("drop", (event) => {
        if (event.dataTransfer.files.length) {
            fileInput.files = event.dataTransfer.files;
            uploadStatus.textContent = `${event.dataTransfer.files[0].name} selected`;
        }
    });

    fileInput.addEventListener("change", () => {
        if (fileInput.files.length) {
            uploadStatus.textContent = `${fileInput.files[0].name} selected`;
        }
    });

    uploadForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        if (!fileInput.files.length) {
            uploadStatus.textContent = "Choose a file first.";
            return;
        }

        uploadStatus.textContent = "Uploading...";
        const formData = new FormData(uploadForm);

        try {
            const response = await fetch(uploadForm.action, { method: "POST", body: formData });
            const data = await response.json();
            if (!response.ok || !data.ok) {
                throw new Error(data.message || "Upload failed.");
            }
            uploadStatus.textContent = "Upload successful. Refreshing...";
            window.location.reload();
        } catch (error) {
            uploadStatus.textContent = error.message || "Upload failed.";
        }
    });

    if (searchInput) {
        searchInput.addEventListener("input", () => {
            const term = searchInput.value.toLowerCase().trim();
            filesTable.querySelectorAll("tbody tr").forEach((row) => {
                const name = (row.querySelector(".file-name")?.textContent || "").toLowerCase();
                if (!name) {
                    return;
                }
                row.style.display = name.includes(term) ? "" : "none";
            });
        });
    }

    document.querySelectorAll(".share-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            activeShareFileId = btn.dataset.fileId;
            if (shareResult) {
                shareResult.innerHTML = "";
            }
            if (shareModal) {
                shareModal.show();
            }
        });
    });

    if (generateShareBtn) {
        generateShareBtn.addEventListener("click", async () => {
            if (!activeShareFileId) {
                return;
            }

            const expiresIn = Math.max(60, Math.min(86400, Number(shareExpiry?.value || 3600)));
            const formData = new FormData();
            formData.append("expires_in", String(expiresIn));

            shareResult.innerHTML = "<p class=\"text-muted\">Generating link...</p>";

            try {
                const response = await fetch(`/share/${activeShareFileId}`, { method: "POST", body: formData });
                const data = await response.json();
                if (!response.ok || !data.ok) {
                    throw new Error(data.message || "Could not generate link.");
                }
                shareResult.innerHTML = `
                    <div class="alert alert-success mb-0">
                        <p class="mb-2">Share link generated (${data.expires_in}s):</p>
                        <a href="${data.share_url}" target="_blank" rel="noopener" class="share-url">${data.share_url}</a>
                    </div>
                `;
            } catch (error) {
                shareResult.innerHTML = `<div class="alert alert-danger mb-0">${error.message || "Failed to generate link."}</div>`;
            }
        });
    }

    function closeSidebar() {
        sidebar?.classList.remove("is-open");
        sidebarBackdrop?.classList.remove("is-open");
    }

    sidebarToggle?.addEventListener("click", () => {
        sidebar?.classList.toggle("is-open");
        sidebarBackdrop?.classList.toggle("is-open");
    });

    sidebarBackdrop?.addEventListener("click", closeSidebar);
})();
