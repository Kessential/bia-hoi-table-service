// Hóa đơn in K80: nút "In phiếu tạm tính" mở hộp thoại in; trang tự in khi vừa thu
// (bản gốc, chỉ một lần) hoặc khi mở từ "In lại bản sao" (?print=1).
(() => {
    for (const button of document.querySelectorAll("[data-print]")) {
        button.addEventListener("click", () => window.print());
    }
    if (document.querySelector("[data-autoprint]")) {
        window.addEventListener("load", () => window.print());
    }
})();
