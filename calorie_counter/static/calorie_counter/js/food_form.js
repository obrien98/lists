const numUnits = document.getElementById("id_numUnits");
const unitSelect = document.getElementById("id_unit");

if (numUnits && unitSelect) {
    unitSelect.addEventListener("change", () => {
        if (unitSelect.value === "serving") {
            numUnits.value = 1;
            numUnits.readOnly = true;
        } else {
            numUnits.readOnly = false;
            numUnits.value = "";
        }
    });
}
