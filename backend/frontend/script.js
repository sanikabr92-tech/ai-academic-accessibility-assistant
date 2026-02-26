async function upload() {
    const file = document.getElementById("pdfFile").files[0];
    const grade = document.getElementById("grade").value;

    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(`http://127.0.0.1:8000/process/?grade=${grade}`, {
        method: "POST",
        body: formData
    });

    const data = await response.json();
    document.getElementById("output").innerText = JSON.stringify(data, null, 2);
}