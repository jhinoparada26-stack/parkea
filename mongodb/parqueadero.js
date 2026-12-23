// Parkea - base de datos del parqueadero
// Se corre con: mongosh --file parqueadero.js  (o pegarlo en la consola _MONGOSH de Compass)
// OJO: borra las colecciones y las vuelve a crear

db = db.getSiblingDB("parqueadero");

// hora de Colombia (la app guarda la hora local, mongosh da UTC)
const CINCO_HORAS = 5 * 60 * 60 * 1000;
const MINUTO = 60 * 1000;
const DIA = 24 * 60 * MINUTO;

const ahora = new Date(Date.now() - CINCO_HORAS);
ahora.setUTCSeconds(0, 0);
const hoy = new Date(ahora);
hoy.setUTCHours(0, 0, 0, 0);

function sumarMinutos(fecha, minutos) {
  return new Date(fecha.getTime() + minutos * MINUTO);
}

// borrar lo anterior
["vehiculos", "espacios", "registros", "tarifas", "mensualidades"].forEach(function (nombre) {
  db.getCollection(nombre).drop();
});

// colecciones con validacion
db.createCollection("tarifas", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["tipo", "valor_hora", "valor_fraccion", "tope_diario", "valor_mensualidad"],
    properties: {
      tipo:              { enum: ["carro", "moto"] },
      valor_hora:        { bsonType: "number", minimum: 0 },
      valor_fraccion:    { bsonType: "number", minimum: 0 },
      tope_diario:       { bsonType: "number", minimum: 0 },
      valor_mensualidad: { bsonType: "number", minimum: 0 }
    }
  } }
});

db.createCollection("espacios", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["numero", "tipo", "estado", "zona"],
    properties: {
      numero: { bsonType: "number", minimum: 1 },
      tipo:   { enum: ["carro", "moto"] },
      estado: { enum: ["libre", "ocupado"] },
      zona:   { enum: ["A", "B", "M"] }
    }
  } }
});

db.createCollection("vehiculos", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["placa", "tipo"],
    properties: {
      placa: { bsonType: "string", pattern: "^([A-Z]{3}[0-9]{3}|[A-Z]{3}[0-9]{2}[A-Z])$" },
      tipo:  { enum: ["carro", "moto"] }
    }
  } }
});

db.createCollection("registros", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["placa", "tipo", "espacio", "hora_entrada", "estado"],
    properties: {
      placa:        { bsonType: "string" },
      tipo:         { enum: ["carro", "moto"] },
      espacio:      { bsonType: "number" },
      hora_entrada: { bsonType: "date" },
      hora_salida:  { bsonType: ["date", "null"] },
      valor:        { bsonType: ["number", "null"] },
      estado:       { enum: ["activo", "finalizado"] }
    }
  } }
});

db.createCollection("mensualidades", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["placa", "tipo", "fecha_inicio", "fecha_fin"],
    properties: {
      placa:        { bsonType: "string" },
      tipo:         { enum: ["carro", "moto"] },
      fecha_inicio: { bsonType: "date" },
      fecha_fin:    { bsonType: "date" }
    }
  } }
});

// indices
db.vehiculos.createIndex({ placa: 1 }, { unique: true });
db.espacios.createIndex({ numero: 1 }, { unique: true });
db.registros.createIndex({ placa: 1, estado: 1 });
db.mensualidades.createIndex({ placa: 1 });

// tarifas
const TARIFAS = [
  { tipo: "carro", valor_hora: 4000, valor_fraccion: 1000, tope_diario: 30000, valor_mensualidad: 180000 },
  { tipo: "moto",  valor_hora: 1600, valor_fraccion: 400,  tope_diario: 10000, valor_mensualidad: 45000 }
];
db.tarifas.insertMany(TARIFAS);
const tarifa = { carro: TARIFAS[0], moto: TARIFAS[1] };

// espacios: 1-15 zona A, 16-30 zona B (carros), 31-50 zona M (motos)
const espacios = [];
for (let numero = 1; numero <= 50; numero++) {
  let tipo = "carro", zona = "A";
  if (numero > 15) zona = "B";
  if (numero > 30) { tipo = "moto"; zona = "M"; }
  espacios.push({ numero: numero, tipo: tipo, estado: "libre", zona: zona });
}
db.espacios.insertMany(espacios);

// vehiculos de ejemplo
db.vehiculos.insertMany([
  { placa: "KLM482", tipo: "carro", marca: "Chevrolet Spark", color: "Gris",     propietario: "Laura Méndez", modelo: "2019", telefono: "3154829910" },
  { placa: "HTR915", tipo: "carro", marca: "Renault Logan",   color: "Blanco",   propietario: "Carlos Ríos" },
  { placa: "NBC307", tipo: "carro", marca: "Mazda 3",         color: "Rojo",     propietario: "Andrea Pabón" },
  { placa: "JPQ628", tipo: "carro", marca: "Kia Picanto",     color: "Azul",     propietario: "Jorge Contreras" },
  { placa: "UVW154", tipo: "carro", marca: "Toyota Corolla",  color: "Negro",    propietario: "Diana Villamizar" },
  { placa: "RST771", tipo: "carro", marca: "Nissan Versa",    color: "Plateado", propietario: "Miguel Ángel Suárez" },
  { placa: "CDE240", tipo: "carro", marca: "Hyundai Accent",  color: "Blanco",   propietario: "Paola Jaimes" },
  { placa: "GHJ863", tipo: "carro", marca: "Volkswagen Gol",  color: "Gris",     propietario: "Luis Fernando Peña" },
  { placa: "WXY519", tipo: "carro", marca: "Renault Duster",  color: "Verde",    propietario: "Sandra Ortega" },
  { placa: "EFG392", tipo: "carro", marca: "Chevrolet Onix",  color: "Rojo",     propietario: "Ricardo Gélvez" },
  { placa: "FGH23K", tipo: "moto",  marca: "Yamaha FZ",       color: "Negro",    propietario: "Kevin Rolón", modelo: "2022", telefono: "3009876543" },
  { placa: "BKT45E", tipo: "moto",  marca: "Honda CB 125",    color: "Rojo",     propietario: "Yuliana Duarte" },
  { placa: "MPL78A", tipo: "moto",  marca: "AKT NKD 125",     color: "Azul",     propietario: "Brayan Carrillo" },
  { placa: "QRS12C", tipo: "moto",  marca: "Bajaj Pulsar NS", color: "Blanco",   propietario: "Natalia Quintero" },
  { placa: "ZXC90F", tipo: "moto",  marca: "Suzuki GN 125",   color: "Negro",    propietario: "Óscar Mora" },
  { placa: "LMN56B", tipo: "moto",  marca: "Yamaha XTZ",      color: "Gris",     propietario: "Camila Rangel" },
  { placa: "TUV34D", tipo: "moto",  marca: "Honda XR 150",    color: "Rojo",     propietario: "Fabián Torres" },
  { placa: "PQR67G", tipo: "moto",  marca: "AKT TT 200",      color: "Verde",    propietario: "Valentina Silva" },
  { placa: "DFG81H", tipo: "moto",  marca: "Bajaj Boxer",     color: "Azul",     propietario: "Héctor Parada" },
  { placa: "JKL29M", tipo: "moto",  marca: "Victory Bomber",  color: "Negro",    propietario: "Marcela Ibáñez" }
]);

// mensualidades: 2 vigentes y 1 vencida
function pase(placa, tipo, diasAtras) {
  const inicio = new Date(hoy.getTime() - diasAtras * DIA);
  return {
    placa: placa, tipo: tipo,
    fecha_inicio: inicio,
    fecha_fin: new Date(inicio.getTime() + 30 * DIA),
    valor_pagado: tarifa[tipo].valor_mensualidad
  };
}
db.mensualidades.insertMany([
  pase("KLM482", "carro", 10),
  pase("FGH23K", "moto", 5),
  pase("HTR915", "carro", 50)
]);
const pases = db.mensualidades.find().toArray();

function teniaPase(placa, fecha) {
  return pases.some(function (p) {
    return p.placa === placa && p.fecha_inicio <= fecha && fecha <= p.fecha_fin;
  });
}

// misma regla de cobro de la app: dias al tope + fracciones de 15 min
function calcularValor(minutos, t) {
  const dias = Math.floor(minutos / 1440);
  const resto = minutos % 1440;
  let fracciones = Math.ceil(resto / 15);
  if (dias === 0 && fracciones === 0) fracciones = 1;
  const valorResto = Math.min(fracciones * t.valor_fraccion, t.tope_diario);
  return dias * t.tope_diario + valorResto;
}

// registros de los ultimos 45 dias (semilla fija para que siempre salgan iguales)
let semilla = 2026;
function aleatorio() {
  semilla = (semilla * 1103515245 + 12345) % 2147483648;
  return semilla / 2147483648;
}
function entero(min, max) {
  return min + Math.floor(aleatorio() * (max - min + 1));
}
function elegirConPeso(lista, pesos) {
  const total = pesos.reduce(function (a, b) { return a + b; }, 0);
  let r = aleatorio() * total;
  for (let i = 0; i < lista.length; i++) {
    r -= pesos[i];
    if (r < 0) return lista[i];
  }
  return lista[lista.length - 1];
}

const placas = db.vehiculos.find({}, { _id: 0, placa: 1, tipo: 1 }).sort({ _id: 1 }).toArray();
const pesosPlaca = [9, 6, 3, 4, 2, 2, 3, 2, 1, 2, 8, 5, 4, 3, 2, 2, 1, 2, 1, 1];
const horas = [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20];
const pesosHora = [2, 6, 8, 6, 4, 4, 6, 5, 4, 3, 4, 5, 4, 2, 1];

function duracion() {
  const r = aleatorio();
  if (r < 0.65) return entero(10, 120);
  if (r < 0.95) return entero(121, 480);
  return entero(481, 1600);
}

const historicos = [];
for (let diasAtras = 45; diasAtras >= 0; diasAtras--) {
  const dia = new Date(hoy.getTime() - diasAtras * DIA);
  const visitas = entero(8, 16);
  for (let i = 0; i < visitas; i++) {
    const v = elegirConPeso(placas, pesosPlaca);
    const entrada = sumarMinutos(dia, elegirConPeso(horas, pesosHora) * 60 + entero(0, 59));
    const minutos = duracion();
    const salida = sumarMinutos(entrada, minutos);
    if (salida >= ahora) continue;
    const mensual = teniaPase(v.placa, salida);
    historicos.push({
      placa: v.placa,
      tipo: v.tipo,
      espacio: v.tipo === "carro" ? entero(1, 30) : entero(31, 50),
      hora_entrada: entrada,
      hora_salida: salida,
      minutos: minutos,
      valor: mensual ? 0 : calcularValor(minutos, tarifa[v.tipo]),
      con_mensualidad: mensual,
      estado: "finalizado"
    });
  }
}
db.registros.insertMany(historicos);

// vehiculos que estan adentro ahora
const dentro = [
  { placa: "KLM482", tipo: "carro", espacio: 1,  hace: 240 },
  { placa: "NBC307", tipo: "carro", espacio: 2,  hace: 185 },
  { placa: "JPQ628", tipo: "carro", espacio: 3,  hace: 130 },
  { placa: "RST771", tipo: "carro", espacio: 4,  hace: 95 },
  { placa: "GHJ863", tipo: "carro", espacio: 5,  hace: 60 },
  { placa: "WXY519", tipo: "carro", espacio: 6,  hace: 25 },
  { placa: "FGH23K", tipo: "moto",  espacio: 31, hace: 280 },
  { placa: "BKT45E", tipo: "moto",  espacio: 32, hace: 150 },
  { placa: "MPL78A", tipo: "moto",  espacio: 33, hace: 75 },
  { placa: "LMN56B", tipo: "moto",  espacio: 34, hace: 40 },
  { placa: "TUV34D", tipo: "moto",  espacio: 35, hace: 15 }
];
db.registros.insertMany(dentro.map(function (d) {
  return {
    placa: d.placa, tipo: d.tipo, espacio: d.espacio,
    hora_entrada: sumarMinutos(ahora, -d.hace),
    hora_salida: null, minutos: null, valor: null,
    con_mensualidad: false, estado: "activo"
  };
}));
db.espacios.updateMany(
  { numero: { $in: dentro.map(function (d) { return d.espacio; }) } },
  { $set: { estado: "ocupado" } }
);

// resumen
print("Base de datos 'parqueadero' cargada:");
["espacios", "tarifas", "vehiculos", "mensualidades", "registros"].forEach(function (nombre) {
  print("  " + nombre.padEnd(14) + String(db.getCollection(nombre).countDocuments({})).padStart(5) + " documentos");
});
print("Abra Compass, refresque y verá la base 'parqueadero'.");
