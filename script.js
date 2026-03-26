function payToll() {
    let vehicle = document.getElementById("vehicle").value;
    let number = document.getElementById("number").value;

    fetch("/pay_toll", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            vehicle: vehicle,
            number: number
        })
    })
    .then(res => res.json())
    .then(data => {

        // QR
        fetch(`/generate_qr/${data.amount}`)
        .then(res => res.json())
        .then(qrData => {
            document.getElementById("qr").src = qrData.qr;
        });

        // Receipt
        fetch(`/receipt/${vehicle}/${data.amount}`)
        .then(res => res.json())
        .then(r => {
            let link = document.createElement("a");
            link.href = r.receipt;
            link.innerText = "Download Receipt";
            document.body.appendChild(link);
        });

        // Traffic Check
        fetch("/traffic")
        .then(res => res.json())
        .then(signalData => {

            if (signalData.signal === "GREEN") {
                setTimeout(() => {
                    window.location.href = "/success";
                }, 2000);
            } else {
                alert("Wait! Signal is " + signalData.signal);
            }

        });

    });
}

function changeLight(color) {
    fetch("/traffic", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ signal: color })
    });

    document.getElementById("light").className = color.toLowerCase();
}