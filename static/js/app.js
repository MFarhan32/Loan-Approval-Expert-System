async function signupUser() {

    const data = {

        name:
            document.getElementById(
                "signup_name"
            ).value,

        email:
            document.getElementById(
                "signup_email"
            ).value,

        password:
            document.getElementById(
                "signup_password"
            ).value
    };

    const response = await fetch(
        "/signup",
        {
            method: "POST",

            headers: {
                "Content-Type":
                    "application/json"
            },

            body: JSON.stringify(data)
        }
    );

    const result = await response.json();

    const ok = result.message && result.message.toLowerCase().includes("success");
    if (typeof showToast === 'function') {
        showToast(result.message, ok ? 'success' : 'error');
    } else {
        alert(result.message);
    }

    if (ok) {
        setTimeout(() => { window.location.href = "/"; }, 1200);
    }
}


async function loginUser() {

    const data = {

        email:
            document.getElementById(
                "login_email"
            ).value,

        password:
            document.getElementById(
                "login_password"
            ).value
    };

    const response = await fetch(
        "/login",
        {
            method: "POST",

            headers: {
                "Content-Type":
                    "application/json"
            },

            body: JSON.stringify(data)
        }
    );

    const result = await response.json();

    if (result.success) {

        if(result.role === "admin"){
            window.location.href =
            "/admin-dashboard";
        }

        else{
            window.location.href =
            "/dashboard";
        }

        document.querySelector(
            ".auth-box"
        ).style.display = "none";

        document.getElementById(
            "app_section"
        ).style.display = "block";

        document.getElementById(
            "name"
        ).value = result.name;

    }

    else {
        if (typeof showToast === 'function') {
            showToast("Invalid email or password.", "error");
        } else {
            alert("Invalid credentials");
        }
    }
}


async function evaluateLoan() {

    const data = {

        name:
            document.getElementById("name").value,

        age:
            document.getElementById("age").value,

        credit_score:
            document.getElementById(
                "credit_score"
            ).value,

        income:
            document.getElementById(
                "income"
            ).value,

        loan_amount:
            document.getElementById(
                "loan_amount"
            ).value,

        existing_debt:
            document.getElementById(
                "existing_debt"
            ).value,

        employment_type:
            document.getElementById(
                "employment_type"
            ).value,

        loan_purpose:
            document.getElementById(
                "loan_purpose"
            ).value
    };

    const response = await fetch(
        "/evaluate",
        {
            method: "POST",

            headers: {
                "Content-Type":
                    "application/json"
            },

            body: JSON.stringify(data)
        }
    );

    const result = await response.json();

    let className = "";

    if (result.decision === "APPROVED") {
        className = "approved";
    }

    else if (result.decision === "REJECTED") {
        className = "rejected";
    }

    else {
        className = "review";
    }

    document.getElementById(
        "result"
    ).innerHTML = `

<div class="result-card">

    <h2 class="${className}">
        ${result.decision}
    </h2>

    <p style="
margin-top:15px;
font-size:18px;
color:#cbd5e1;
">
    ${result.summary}
</p>

    <div class="progress-container">

        <div class="progress-bar"
        style="width:${result.confidence}%">

            ${result.confidence}%

        </div>

    </div>

    <div class="analytics-grid">

        <div class="analytics-card">

            <h3>Certainty Factor</h3>

            <p>
                ${result.certainty_factor}
            </p>

        </div>

        <div class="analytics-card">

            <h3>Risk Level</h3>

            <p>
                ${result.risk_level}
            </p>

        </div>

        <div class="analytics-card">

            <h3>Interest Rate</h3>

            <p>
                ${result.interest_rate}%
            </p>

        </div>

        <div class="analytics-card">

            <h3>Estimated EMI</h3>

            <p>
                ${result.emi}
            </p>

        </div>

        <div class="analytics-card">

            <h3>Loan Recommendation</h3>

            <p>
                ${result.recommended_amount}
            </p>

        </div>

        <div class="analytics-card">

            <h3>AI Confidence</h3>

            <p>
                ${result.confidence}%
            </p>

        </div>

    </div>

    <div class="info-box">

        <h3 class="section-title">
            Fired Rules
        </h3>

        <ul>

            ${result.fired_rules.map(
        r => `<li>${r}</li>`
    ).join("")}

        </ul>

        <h3 class="section-title">
            AI Reasoning Trace
        </h3>

        <ul>

            ${result.reasons.map(
        r => `<li>${r}</li>`
    ).join("")}

        </ul>

    </div>

</div>
`;
}