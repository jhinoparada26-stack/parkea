from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo.errors import PyMongoError

import config
from db import verificar_conexion
from services import espacios, registros, mensualidades, reportes, tarifas, clientes
from services.validaciones import ErrorNegocio

# configuracion de flask
app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY


# filtros para mostrar plata, fechas y tiempos en las paginas
@app.template_filter("moneda")
def formato_moneda(valor):
    if valor is None:
        return "-"
    return "$" + f"{int(valor):,}".replace(",", ".")


@app.template_filter("fecha")
def formato_fecha(fecha):
    if not fecha:
        return "-"
    return fecha.strftime("%d/%m/%Y %I:%M %p").replace("AM", "a. m.").replace("PM", "p. m.")


@app.template_filter("duracion")
def formato_duracion(minutos):
    if minutos is None:
        return "-"
    dias, resto = divmod(int(minutos), 1440)
    horas, mins = divmod(resto, 60)
    partes = []
    if dias:
        partes.append(f"{dias} d")
    if horas:
        partes.append(f"{horas} h")
    partes.append(f"{mins} min")
    return " ".join(partes)


# datos que se usan en todas las plantillas
@app.context_processor
def datos_globales():
    return {
        "db_conectada": verificar_conexion(),
        "ahora": datetime.now(),
        "nombre_app": config.NOMBRE_APP,
        "lema_app": config.LEMA_APP,
    }


# si mongo esta apagado sale esta pagina en vez del error
@app.errorhandler(PyMongoError)
def error_base_datos(error):
    return render_template("error_db.html", detalle=str(error)[:200]), 503


# rutas del menu
@app.route("/")
def dashboard():
    resumen = espacios.resumen_espacios()
    total_hoy, salidas_hoy = reportes.ingresos_hoy()
    dentro = resumen["carro"]["ocupados"] + resumen["moto"]["ocupados"]
    return render_template(
        "dashboard.html",
        resumen=resumen,
        dentro=dentro,
        total_hoy=total_hoy,
        salidas_hoy=salidas_hoy,
        lista_espacios=espacios.listar_espacios(),
        ultimos=registros.vehiculos_dentro()[-5:][::-1],
    )


@app.route("/entrada", methods=["GET", "POST"])
def entrada():
    if request.method == "POST":
        try:
            ticket = registros.registrar_entrada(
                request.form.get("placa", ""),
                request.form.get("tipo", ""),
                request.form.get("marca", ""),
                request.form.get("color", ""),
                request.form.get("propietario", ""),
                request.form.get("zona", ""),
                request.form.get("espacio", ""),
            )
            return render_template("ticket.html", ticket=ticket)
        except ErrorNegocio as error:
            flash(str(error), "danger")
    return render_template("entrada.html", resumen=espacios.resumen_espacios(),
                           lista_espacios=espacios.listar_espacios(), form=request.form)


@app.route("/salida", methods=["GET", "POST"])
def salida():
    if request.method == "POST":
        try:
            recibo = registros.registrar_salida(request.form.get("placa", ""))
            return render_template("recibo.html", recibo=recibo)
        except ErrorNegocio as error:
            flash(str(error), "danger")
    return render_template("salida.html", placa=request.args.get("placa", ""),
                           dentro=registros.vehiculos_dentro())


@app.route("/vehiculos")
def vehiculos():
    q = request.args.get("q", "")
    tipo = request.args.get("tipo", "")
    zona = request.args.get("zona", "")
    lista = registros.vehiculos_dentro(q, tipo, zona)
    return render_template("vehiculos.html", lista=lista, q=q, tipo=tipo, zona=zona)


@app.route("/historial")
def historial():
    placa = request.args.get("placa", "")
    datos = None
    if placa:
        try:
            datos = registros.historial_placa(placa)
        except ErrorNegocio as error:
            flash(str(error), "warning")
    return render_template("historial.html", placa=placa, datos=datos)


@app.route("/mensualidades", methods=["GET", "POST"])
def mensualidades_view():
    if request.method == "POST":
        try:
            pase, renovado = mensualidades.crear_o_renovar(
                request.form.get("placa", ""),
                request.form.get("tipo", ""),
                request.form.get("propietario", ""),
            )
            accion = "renovada" if renovado else "creada"
            flash(f"Mensualidad {accion} para {pase['placa']}: vigente hasta "
                  f"{pase['fecha_fin'].strftime('%d/%m/%Y')}.", "success")
            # redirect para que al recargar no se cree otro pase
            return redirect(url_for("mensualidades_view", q=pase["placa"]))
        except ErrorNegocio as error:
            flash(str(error), "danger")

    q = request.args.get("q", "")
    return render_template(
        "mensualidades.html",
        pases=mensualidades.listar_mensualidades(q),
        tarifas=tarifas.listar_tarifas(),
        q=q,
    )


@app.route("/clientes", methods=["GET", "POST"])
def clientes_view():
    if request.method == "POST":
        try:
            cliente, es_nuevo = clientes.registrar_cliente(
                request.form.get("placa", ""),
                request.form.get("tipo", ""),
                request.form.get("marca", ""),
                request.form.get("modelo", ""),
                request.form.get("color", ""),
                request.form.get("propietario", ""),
                request.form.get("telefono", ""),
            )
            accion = "registrado" if es_nuevo else "actualizado"
            flash(f"Cliente {accion}: {cliente['propietario']} con la placa {cliente['placa']}.", "success")
            return redirect(url_for("clientes_view", q=cliente["placa"]))
        except ErrorNegocio as error:
            flash(str(error), "danger")
            form = request.form
    else:
        # si viene ?editar=PLACA se llenan los datos para editar
        form = clientes.buscar_cliente(request.args.get("editar", "")) or {}

    q = request.args.get("q", "")
    return render_template("clientes.html", form=form, q=q,
                           lista=clientes.listar_clientes(q))


@app.route("/reportes")
def reportes_view():
    por_dia = reportes.ingresos_por_dia(30)
    por_mes = reportes.ingresos_por_mes()
    ocupacion, ocupacion_general = reportes.ocupacion()
    return render_template(
        "reportes.html",
        por_dia=por_dia,
        por_mes=por_mes,
        total_30_dias=sum(d["total"] for d in por_dia),
        frecuentes=reportes.vehiculos_frecuentes(10),
        promedios=reportes.tiempo_promedio(),
        por_hora=reportes.entradas_por_hora(),
        ocupacion=ocupacion,
        ocupacion_general=ocupacion_general,
    )


if __name__ == "__main__":
    app.run(debug=True)
