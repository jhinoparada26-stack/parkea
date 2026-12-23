// Parkea - consultas de ejemplo (solo leen datos)
// mongosh --file consultas.js

db = db.getSiblingDB("parqueadero");

const ahora = new Date(Date.now() - 5 * 60 * 60 * 1000);

// 1. vehiculos que estan dentro, el que lleva mas tiempo primero
print("\n1) Vehículos dentro del parqueadero");
printjson(
  db.registros.find(
    { estado: "activo" },
    { _id: 0, placa: 1, tipo: 1, espacio: 1, hora_entrada: 1 }
  ).sort({ hora_entrada: 1 }).toArray()
);

// 2. espacios libres por tipo
print("\n2) Espacios libres por tipo");
printjson(
  db.espacios.aggregate([
    { $match: { estado: "libre" } },
    { $group: { _id: "$tipo", libres: { $sum: 1 } } },
    { $sort: { _id: 1 } }
  ]).toArray()
);

// 3. mensualidades vigentes
print("\n3) Mensualidades vigentes");
printjson(
  db.mensualidades.find(
    { fecha_inicio: { $lte: ahora }, fecha_fin: { $gte: ahora } },
    { _id: 0, placa: 1, tipo: 1, fecha_fin: 1 }
  ).toArray()
);

// 4. ingresos por dia de la ultima semana
const hace7dias = new Date(ahora);
hace7dias.setUTCHours(0, 0, 0, 0);
hace7dias.setUTCDate(hace7dias.getUTCDate() - 6);

print("\n4) Ingresos por día (últimos 7 días)");
printjson(
  db.registros.aggregate([
    { $match: { estado: "finalizado", hora_salida: { $gte: hace7dias } } },
    { $group: {
        _id: { $dateToString: { format: "%Y-%m-%d", date: "$hora_salida" } },
        ingresos: { $sum: "$valor" },
        salidas: { $sum: 1 }
    } },
    { $sort: { _id: 1 } }
  ]).toArray()
);

// 5. los 5 vehiculos que mas vienen, con su propietario
print("\n5) Top 5 vehículos más frecuentes");
printjson(
  db.registros.aggregate([
    { $group: {
        _id: "$placa",
        visitas: { $sum: 1 },
        pagado: { $sum: { $ifNull: ["$valor", 0] } }
    } },
    { $sort: { visitas: -1, pagado: -1 } },
    { $limit: 5 },
    { $lookup: { from: "vehiculos", localField: "_id", foreignField: "placa", as: "vehiculo" } },
    { $project: {
        _id: 0,
        placa: "$_id",
        visitas: 1,
        pagado: 1,
        propietario: { $first: "$vehiculo.propietario" }
    } }
  ]).toArray()
);
