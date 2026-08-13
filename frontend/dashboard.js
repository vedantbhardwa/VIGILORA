/* ============================================================
   VIGILORA FRONTEND
============================================================ */


const API_BASE_URL =
    "http://127.0.0.1:8000";


/* ============================================================
   HELPERS
============================================================ */

function el(id) {

    return document.getElementById(id);

}


async function api(endpoint) {

    const url =
        API_BASE_URL + endpoint;


    console.log(
        "API:",
        url
    );


    const response =
        await fetch(url);


    if (!response.ok) {

        throw new Error(
            `${response.status} ${endpoint}`
        );

    }


    return await response.json();

}


/* ============================================================
   BACKEND STATUS
============================================================ */

async function checkBackend() {

    try {

        await api("/health");


        el(
            "connectionDot"
        ).style.background =
            "#22c55e";


        el(
            "connectionText"
        ).textContent =
            "Backend Connected";


        return true;

    } catch (error) {

        console.error(
            "Backend error:",
            error
        );


        el(
            "connectionDot"
        ).style.background =
            "#ef4444";


        el(
            "connectionText"
        ).textContent =
            "Backend Offline";


        return false;

    }

}


/* ============================================================
   ANALYTICS
============================================================ */

async function loadAnalytics() {

    try {

        const response =
            await api(
                "/analytics"
            );


        console.log(
            "Analytics:",
            response
        );


        const data =
            response.analytics ||
            response;


        const total =
            data.total_crimes ??
            data.totalCrimes ??
            0;


        const types =
            data.crime_types ||
            data.crimeTypes ||
            {};


        const areas =
            data.areas ||
            {};


        el(
            "totalCrimes"
        ).textContent =
            total;


        el(
            "crimeTypes"
        ).textContent =
            Array.isArray(types)
                ? types.length
                : Object.keys(types).length;


        el(
            "crimeAreas"
        ).textContent =
            Array.isArray(areas)
                ? areas.length
                : Object.keys(areas).length;


        return true;

    } catch (error) {

        console.error(
            "Analytics error:",
            error
        );


        el(
            "totalCrimes"
        ).textContent =
            "N/A";


        el(
            "crimeTypes"
        ).textContent =
            "N/A";


        el(
            "crimeAreas"
        ).textContent =
            "N/A";


        return false;

    }

}


/* ============================================================
   CRIMES
============================================================ */

async function loadCrimes(
    crimeType = "",
    area = ""
) {

    try {

        const params =
            new URLSearchParams();


        if (crimeType) {

            params.set(
                "crime_type",
                crimeType
            );

        }


        if (area) {

            params.set(
                "area",
                area
            );

        }


        const query =
            params.toString()
                ? "?" +
                  params.toString()
                : "";


        const response =
            await api(
                "/crimes" +
                query
            );


        const crimes =
            Array.isArray(response)
                ? response
                : response.crimes || [];


        renderCrimes(
            crimes
        );


        renderCharts(
            crimes
        );


        return crimes;

    } catch (error) {

        console.error(
            "Crimes error:",
            error
        );


        el(
            "crimeTable"
        ).innerHTML = `
            <tr>
                <td colspan="5">
                    ⚠️ Crime data unavailable
                </td>
            </tr>
        `;


        return [];

    }

}


/* ============================================================
   RENDER CRIMES
============================================================ */

function renderCrimes(
    crimes
) {

    const table =
        el(
            "crimeTable"
        );


    if (!crimes.length) {

        table.innerHTML = `
            <tr>
                <td colspan="5">
                    No crime records found.
                </td>
            </tr>
        `;

        return;

    }


    table.innerHTML =
        crimes
            .map(
                crime => `

                <tr>

                    <td>
                        ${crime.id ?? "—"}
                    </td>

                    <td>
                        ${
                            crime.crime_type ??
                            "—"
                        }
                    </td>

                    <td>
                        ${
                            crime.area ??
                            "—"
                        }
                    </td>

                    <td>
                        ${
                            crime.date ??
                            "—"
                        }
                    </td>

                    <td>
                        ${
                            crime.time ??
                            "—"
                        }
                    </td>

                </tr>

            `
            )
            .join("");

}


/* ============================================================
   CHARTS WITHOUT EXTERNAL LIBRARIES
============================================================ */

function renderCharts(
    crimes
) {

    const crimeCounts = {};

    const areaCounts = {};


    crimes.forEach(
        crime => {

            const type =
                crime.crime_type ||
                "Unknown";


            const area =
                crime.area ||
                "Unknown";


            crimeCounts[type] =
                (
                    crimeCounts[type] ||
                    0
                ) + 1;


            areaCounts[area] =
                (
                    areaCounts[area] ||
                    0
                ) + 1;

        }
    );


    renderBars(
        "crimeChart",
        crimeCounts
    );


    renderBars(
        "areaChart",
        areaCounts
    );

}


function renderBars(
    elementId,
    data
) {

    const container =
        el(
            elementId
        );


    const entries =
        Object.entries(
            data
        );


    if (!entries.length) {

        container.innerHTML =
            "No data available.";

        return;

    }


    const maximum =
        Math.max(
            ...entries.map(
                item => item[1]
            )
        );


    container.innerHTML =
        entries
            .map(
                ([name, count]) => {

                    const width =
                        maximum > 0
                            ? (
                                count /
                                maximum
                            ) * 100
                            : 0;


                    return `

                        <div
                            style="
                                margin-bottom:15px;
                            "
                        >

                            <div>
                                <strong>
                                    ${name}
                                </strong>

                                <span>
                                    —
                                    ${count}
                                </span>
                            </div>

                            <div
                                style="
                                    margin-top:6px;
                                    height:9px;
                                    background:#e5e7eb;
                                    border-radius:10px;
                                "
                            >

                                <div
                                    style="
                                        width:${width}%;
                                        height:100%;
                                        background:#2563eb;
                                        border-radius:10px;
                                    "
                                ></div>

                            </div>

                        </div>

                    `;

                }
            )
            .join("");

}


/* ============================================================
   HOTSPOTS
============================================================ */

async function loadHotspots() {

    const container =
        el(
            "hotspotContainer"
        );


    try {

        const response =
            await api(
                "/hotspots"
            );


        const hotspots =
            Array.isArray(response)
                ? response
                : response.hotspots || [];


        if (!hotspots.length) {

            container.innerHTML = `
                <div class="panel">
                    No hotspot data available.
                </div>
            `;

            return;

        }


        container.innerHTML =
            hotspots
                .map(
                    item => `

                    <div class="panel">

                        <h3>
                            📍
                            ${
                                item.area ??
                                item.name ??
                                "Unknown"
                            }
                        </h3>

                        <p>
                            Crime count:
                            ${
                                item.count ??
                                item.crime_count ??
                                "—"
                            }
                        </p>

                    </div>

                `
                )
                .join("");

    } catch (error) {

        console.warn(
            "Hotspots unavailable:",
            error
        );


        container.innerHTML = `
            <div class="panel">
                ⚠️ Hotspot API unavailable.
            </div>
        `;

    }

}


/* ============================================================
   INSIGHTS
============================================================ */

async function loadInsights() {

    const container =
        el(
            "insightContainer"
        );


    try {

        const response =
            await api(
                "/insights"
            );


        const insights =
            response.insights ||
            response.data ||
            response;


        if (
            !Array.isArray(
                insights
            )
        ) {

            container.innerHTML = `
                <div class="panel">
                    AI insights received successfully.
                </div>
            `;

            return;

        }


        container.innerHTML =
            insights.length

                ? insights
                    .map(
                        item => `

                        <div class="panel">

                            🤖

                            ${
                                typeof item ===
                                "string"

                                    ? item

                                    : item.text ??
                                      item.message ??
                                      JSON.stringify(
                                          item
                                      )
                            }

                        </div>

                    `
                    )
                    .join("")

                : `
                    <div class="panel">
                        No AI insights available.
                    </div>
                `;


    } catch (error) {

        console.warn(
            "Insights unavailable:",
            error
        );


        container.innerHTML = `
            <div class="panel">
                ⚠️ AI insights unavailable.
            </div>
        `;

    }

}


/* ============================================================
   PREDICTION
============================================================ */

async function loadPrediction() {

    const container =
        el(
            "predictionStatus"
        );


    try {

        const response =
            await api(
                "/model/evaluation"
            );


        const data =
            response.evaluation ||
            response;


        container.innerHTML = `

            <h3>
                Machine Learning Model
            </h3>

            <p>
                Status:
                ${
                    data.status ??
                    "Available"
                }
            </p>

            <p>
                MAE:
                ${
                    data.mae ??
                    data.MAE ??
                    "—"
                }
            </p>

            <p>
                RMSE:
                ${
                    data.rmse ??
                    data.RMSE ??
                    "—"
                }
            </p>

            <p>
                R²:
                ${
                    data.r2 ??
                    data.R2 ??
                    "—"
                }
            </p>

        `;


        el(
            "mlStatus"
        ).textContent =
            "Available";


    } catch (error) {

        console.warn(
            "Prediction unavailable:",
            error
        );


        container.innerHTML = `

            <h3>
                ⚠️ Prediction Model
            </h3>

            <p>
                Prediction is currently unavailable.
            </p>

            <p>
                The dashboard and crime analytics
                remain available.
            </p>

        `;


        el(
            "mlStatus"
        ).textContent =
            "Limited";

    }

}


/* ============================================================
   FILTER
============================================================ */

async function filterCrimes() {

    const crimeType =
        el(
            "crimeFilter"
        ).value.trim();


    const area =
        el(
            "areaFilter"
        ).value.trim();


    await loadCrimes(
        crimeType,
        area
    );

}


function resetFilters() {

    el(
        "crimeFilter"
    ).value = "";


    el(
        "areaFilter"
    ).value = "";


    loadCrimes();

}


/* ============================================================
   NAVIGATION
============================================================ */

function showSection(
    sectionId
) {

    document
        .querySelectorAll(
            ".section"
        )
        .forEach(
            section => {

                section.classList.remove(
                    "active"
                );

            }
        );


    const target =
        el(
            sectionId
        );


    if (target) {

        target.classList.add(
            "active"
        );

    }


    if (
        sectionId ===
        "crimesSection"
    ) {

        loadCrimes();

    }


    if (
        sectionId ===
        "hotspotsSection"
    ) {

        loadHotspots();

    }


    if (
        sectionId ===
        "insightsSection"
    ) {

        loadInsights();

    }


    if (
        sectionId ===
        "predictionSection"
    ) {

        loadPrediction();

    }

}


/* ============================================================
   START VIGILORA
============================================================ */

async function startVigilora() {

    console.log(
        "🚀 VIGILORA START"
    );


    el(
        "dashboardStatus"
    ).textContent =
        "Connecting to VIGILORA backend...";


    const connected =
        await checkBackend();


    if (!connected) {

        el(
            "dashboardStatus"
        ).textContent =
            "⚠️ Backend unavailable. Start FastAPI on port 8000.";

        return;

    }


    el(
        "dashboardStatus"
    ).textContent =
        "Loading crime analytics...";


    /*
     * IMPORTANT:
     * Each API is independent.
     *
     * Prediction failure will NOT
     * stop Analytics.
     */


    await loadAnalytics();


    await loadCrimes();


    await loadHotspots();


    await loadInsights();


    await loadPrediction();


    el(
        "dashboardStatus"
    ).textContent =
        "✅ VIGILORA dashboard ready";


    console.log(
        "✅ VIGILORA READY"
    );

}


/* ============================================================
   START
============================================================ */

document.addEventListener(
    "DOMContentLoaded",
    () => {

        startVigilora();

    }
);