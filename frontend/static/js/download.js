async function downloadFile(url, filename) {
  if (!url) return;

  if (window.pywebview && window.pywebview.api && window.pywebview.api.save_file) {
    const result = await window.pywebview.api.save_file(url, filename);
    if (result && result.ok === false && !result.cancelled) {
      alert(result.error || "Erreur lors de l'enregistrement du fichier.");
    }
    return;
  }

  const a = document.createElement("a");
  a.href = url;
  a.download = filename || "";
  document.body.appendChild(a);
  a.click();
  a.remove();
}
