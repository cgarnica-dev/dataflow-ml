"use strict";

const $ = id => document.getElementById(id);

const provincia = $("provincia");
const canton = $("canton");
const fecha = $("fecha");
const boton = $("consultar");

let territorios = [];

const numero = (value, digits = 2) =>
    new Intl.NumberFormat("es-EC", {
        minimumFractionDigits: digits,
        maximumFractionDigits: digits
    }).format(value);

const porcentaje = value => numero(value * 100) + " %";

async function api(path, params = {}) {
    const query = new URLSearchParams(params).toString();

    const response = await fetch(
        path + (query ? "?" + query : ""),
        {
            headers: { Accept: "application/json" }
        }
    );

    const data = await response.json();

    if (!response.ok) {
        const error = new Error(
            typeof data.detail === "string"
                ? data.detail
                : "No se pudo completar la consulta."
        );

        error.status = response.status;
        throw error;
    }

    return data;
}

function elemento(tag, texto, clase) {
    const node = document.createElement(tag);

    node.textContent = texto;

    if (clase) {
        node.className = clase;
    }

    return node;
}

function linea(contenedor, etiqueta, valor) {
    const row = elemento("div", "", "result-line");

    row.append(
        elemento("span", etiqueta + ": "),
        elemento("strong", String(valor))
    );

    contenedor.append(row);
}

function opciones(select, valores) {
    select.replaceChildren();

    valores.forEach(value => {
        const option = elemento("option", value);
        option.value = value;
        select.append(option);
    });
}

function actualizarCantones() {
    const disponibles = territorios
        .filter(t => t.provincia === provincia.value)
        .map(t => t.canton);

    opciones(canton, [...new Set(disponibles)].sort());
}

function tarjetaModelo(titulo, algoritmo, metricas) {
    const card = elemento("article", "", "panel");

    card.append(
        elemento("h3", titulo),
        elemento("p", algoritmo, "muted")
    );

    Object.entries(metricas).forEach(([nombre, valor]) => {
        linea(card, nombre, valor);
    });

    $("model-cards").append(card);
}

function mostrarModelos(data) {
    $("model-cards").replaceChildren();

    const riesgo = data.riesgo.metricas_evaluacion;

    const hectareas = data.hectareas.evaluacion.find(
        m => m.Modelo === data.hectareas.modelo
    );

    const afectacion = data.afectacion.evaluacion.find(
        m => m.Modelo === data.afectacion.modelo
    );

    $("auc").textContent = porcentaje(riesgo.roc_auc);
    $("recall").textContent = porcentaje(riesgo.recall);

    $("total-modelos").textContent = Object.keys(data).length;

    tarjetaModelo("ML 06 · Riesgo", data.riesgo.modelo, {
        "Average Precision": numero(riesgo.average_precision, 4),
        "ROC-AUC": porcentaje(riesgo.roc_auc),
        "Recall": porcentaje(riesgo.recall),
        "Precision": porcentaje(riesgo.precision),
        "Brier Score": numero(riesgo.brier, 6)
    });

    tarjetaModelo("ML 04 · Hectáreas", data.hectareas.modelo, {
        "MAE": numero(hectareas.MAE) + " ha",
        "RMSE": numero(hectareas.RMSE) + " ha",
        "R²": numero(hectareas.R2, 4)
    });

    tarjetaModelo("ML 05 · Afectación", data.afectacion.modelo, {
        "F1 macro": porcentaje(afectacion["F1 macro"]),
        "Balanced Accuracy": porcentaje(
            afectacion["Balanced Accuracy"]
        ),
        "Accuracy": porcentaje(afectacion.Accuracy)
    });
}

function mostrarRiesgo(data) {
    const container = $("risk-result");

    container.replaceChildren();

    linea(
        container,
        "Periodo del modelo",
        data.periodo_modelo
    );

    if (data.periodo_modelo === "Entrenamiento") {
        container.append(
            elemento(
                "p",
                "Resultado sobre datos de entrenamiento. " +
                "No representa una evaluacion independiente.",
                "muted"
            )
        );
    } else if (data.periodo_modelo === "Validacion") {
        container.append(
            elemento(
                "p",
                "Dato utilizado durante la seleccion del modelo.",
                "muted"
            )
        );
    }


    container.append(
        elemento(
            "p",
            data.prioridad_experimental
                ? "Caso priorizado por el modelo"
                : "Caso no priorizado por el modelo",
            data.prioridad_experimental
                ? "priority"
                : "no-priority"
        )
    );

    linea(
        container,
        "Puntaje de riesgo",
        numero(data.puntuacion_riesgo, 5)
    );

    linea(
        container,
        "Umbral de decisión",
        numero(data.umbral, 5)
    );

    linea(
        container,
        "Incendio registrado",
        data.incendio_registrado ? "Sí" : "No"
    );

    const coincide =
        data.prioridad_experimental === data.incendio_registrado;

    linea(
        container,
        "Comparación histórica",
        coincide ? "Coincide con el registro" : "No coincide con el registro"
    );

    container.append(
        elemento(
            "p",
            "El puntaje no representa una probabilidad calibrada.",
            "muted"
        )
    );
}

function mostrarImpacto(data) {
    const container = $("impact-result");

    container.replaceChildren();

    linea(
        container,
        "Periodo del modelo",
        data.periodo_modelo
    );

    if (data.periodo_modelo === "Entrenamiento") {
        container.append(
            elemento(
                "p",
                "Resultado sobre datos de entrenamiento. " +
                "No representa una evaluacion independiente.",
                "muted"
            )
        );
    } else if (data.periodo_modelo === "Validacion") {
        container.append(
            elemento(
                "p",
                "Dato utilizado durante la seleccion del modelo.",
                "muted"
            )
        );
    }


    linea(container, "Registros encontrados", data.total_registros);

    data.resultados.forEach(registro => {
        container.append(
            elemento("h4", "Registro " + registro.registro)
        );

        linea(
            container,
            "Hectáreas estimadas",
            numero(registro.hectareas_estimadas, 4)
        );

        linea(
            container,
            "Hectáreas registradas",
            numero(registro.hectareas_registradas, 4)
        );

        linea(container, "Nivel estimado", registro.nivel_estimado);
        linea(container, "Nivel real registrado", registro.nivel_registrado);
    });

    container.append(
        elemento(
            "p",
            "Estimaciones realizadas sobre incendios registrados. " +
            "No indican si ocurrirá un incendio en el futuro.",
            "muted"
        )
    );

    if (data.total_registros > data.registros_mostrados) {
        container.append(
            elemento(
                "p",
                "Mostrando " + data.registros_mostrados +
                " de " + data.total_registros + " registros.",
                "muted"
            )
        );
    }
}

async function consultar(event) {
    event.preventDefault();

    boton.disabled = true;
    $("query-status").textContent = "Consultando información...";
    $("risk-result").textContent = "Procesando...";
    $("impact-result").textContent = "Procesando...";

    const params = {
        provincia: provincia.value,
        canton: canton.value,
        fecha: fecha.value
    };

    const [riesgo, impacto] = await Promise.allSettled([
        api("/api/riesgo", params),
        api("/api/impacto", params)
    ]);

    if (riesgo.status === "fulfilled") {
        mostrarRiesgo(riesgo.value);
    } else {
        $("risk-result").textContent = riesgo.reason.message;
    }

    if (impacto.status === "fulfilled") {
        mostrarImpacto(impacto.value);
    } else if (impacto.reason.status === 404) {
        $("impact-result").textContent =
            "No existen incendios registrados para esta consulta.";
    } else {
        $("impact-result").textContent = impacto.reason.message;
    }

    const fallo = riesgo.status === "rejected" ||
        (impacto.status === "rejected" &&
         impacto.reason.status !== 404);

    $("query-status").textContent = fallo
        ? "No se pudieron obtener todos los resultados."
        : "Consulta realizada.";

    boton.disabled = false;
}

async function iniciar() {
    try {
        const [health, modelos, cobertura] = await Promise.all([
            api("/api/health"),
            api("/api/modelos"),
            api("/api/territorios")
        ]);

        if (health.estado !== "disponible") {
            throw new Error("No se encontraron todos los modelos.");
        }

        territorios = cobertura.territorios;

        $("total-cantones").textContent = cobertura.total;

        opciones(
            provincia,
            [...new Set(
                territorios.map(t => t.provincia)
            )].sort()
        );

        actualizarCantones();

        fecha.min = cobertura.fecha_minima;
        fecha.max = cobertura.fecha_maxima;
        fecha.value = cobertura.fecha_minima;

        $("periodo").textContent =
            "Periodo disponible: " +
            cobertura.fecha_minima + " a " +
            cobertura.fecha_maxima;

        mostrarModelos(modelos);

        $("system-status").textContent = "Sistema disponible";

        boton.disabled = false;

    } catch (error) {
        $("system-status").textContent = "No se pudo cargar el sistema";
        $("query-status").textContent = error.message;
        $("query-status").className = "error";
    }
}

provincia.addEventListener("change", actualizarCantones);

$("query-form").addEventListener("submit", consultar);

iniciar();
