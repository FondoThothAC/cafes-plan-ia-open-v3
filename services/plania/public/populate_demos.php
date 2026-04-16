<?php
require_once __DIR__ . '/../config/database.php';

try {
    $dsn = "mysql:host={$config['host']};dbname={$config['database']};charset=utf8mb4";
    $pdo = new PDO($dsn, $config['user'], $config['password'], [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::MYSQL_ATTR_INIT_COMMAND => "SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci"
    ]);

    // JSON Data for Granja Avícola (demo1)
    $bomAves = json_encode([
        ["id" => "1", "producto" => "Cartón de Huevo (30 pzs) Blanco", "precio_venta" => "85.00", "costo_unitario" => "55.00", "margen" => "35%"],
        ["id" => "2", "producto" => "Cartón de Huevo (30 pzs) Rojo", "precio_venta" => "95.00", "costo_unitario" => "60.00", "margen" => "36%"],
        ["id" => "3", "producto" => "Gallina de descarte (Kg)", "precio_venta" => "35.00", "costo_unitario" => "20.00", "margen" => "42%"]
    ], JSON_UNESCAPED_UNICODE);

    $competenciaAves = json_encode([
        ["nombre" => "Huevo San Juan", "fortaleza" => "Distribución nacional", "debilidad" => "Precio elevado", "precio" => "98.00"],
        ["nombre" => "Bachoco", "fortaleza" => "Reconocimiento de marca", "debilidad" => "Calidad percibida", "precio" => "95.00"],
        ["nombre" => "Productores Locales", "fortaleza" => "Precio bajo", "debilidad" => "Poca higiene y empaque", "precio" => "75.00"]
    ], JSON_UNESCAPED_UNICODE);

    // JSON Data for Carpintería (demo2)
    $bomMuebles = json_encode([
        ["id" => "1", "producto" => "Comedor 6 sillas Pino", "precio_venta" => "8500.00", "costo_unitario" => "4200.00", "margen" => "50%"],
        ["id" => "2", "producto" => "Clóset MDF Melamina (metro)", "precio_venta" => "3500.00", "costo_unitario" => "1800.00", "margen" => "48%"],
        ["id" => "3", "producto" => "Puerta Tambor interior", "precio_venta" => "1200.00", "costo_unitario" => "650.00", "margen" => "45%"]
    ], JSON_UNESCAPED_UNICODE);

    $competenciaMuebles = json_encode([
        ["nombre" => "Mueblerías de Cadena (Coppel)", "fortaleza" => "Crédito fácil", "debilidad" => "Mala calidad (Aglomerado)", "precio" => "Múltiple"],
        ["nombre" => "Carpintería 'El Maestro'", "fortaleza" => "Conocido en la colonia", "debilidad" => "Informal, no entrega a tiempo", "precio" => "Medio"],
        ["nombre" => "Home Depot", "fortaleza" => "Disponibilidad inmediata", "debilidad" => "Medidas estándar, no a medida", "precio" => "Alto"]
    ], JSON_UNESCAPED_UNICODE);

    // Update Granja Avicola
    $stmt1 = $pdo->prepare("
        UPDATE proyectos_negocio 
        SET 
            d3_competidores_json = :comp,
            e3_productos_bom_json = :bom,
            b3_propuesta_valor = 'Huevos frescos de granja local con entrega a domicilio el mismo día de la recolección',
            d1_segmento_cliente = 'Familias de clase media, tiendas de abarrotes de la zona sur, y panaderías locales',
            d5_ventaja_competitiva = 'Frescura garantizada y trato directo sin intermediarios, lo que permite un precio competitivo.',
            f1_identidad_marca = 'Huevos del Sol - Frescura que ilumina tu mesa',
            f2_estrategia_precios = 'Penetración - Ligeramente por debajo de las marcas nacionales pero superior al productor informal',
            f3_canales_venta = '[\"Venta directa granja\", \"Ruta de reparto a tiendas\", \"WhatsApp / Domicilio\"]',
            f4_estrategia_promocion = 'Muestreo en panaderías, flyers en la zona, y programa de lealtad por WhatsApp',
            g5_costos_fijos_mensuales = 25000.00,
            g8_inversion_inicial = 450000.00
        WHERE a1_nombre_negocio LIKE '%Granja Avícola%'
    ");
    $stmt1->execute([
        'comp' => $competenciaAves,
        'bom' => $bomAves
    ]);

    // Update Carpintería
    $stmt2 = $pdo->prepare("
        UPDATE proyectos_negocio 
        SET 
            d3_competidores_json = :comp,
            e3_productos_bom_json = :bom,
            b3_propuesta_valor = 'Muebles sobre medida con acabados premium y garantía de entrega a tiempo',
            d1_segmento_cliente = 'Parejas jóvenes recién casadas y constructoras buscando acabados de carpintería',
            d5_ventaja_competitiva = 'Puntualidad suiza en la entrega y render 3D antes de fabricar para que el cliente vea el resultado.',
            f1_identidad_marca = 'Muebles Roble - Calidad que perdura',
            f2_estrategia_precios = 'Valor agregado - Precio medio-alto justificado por el diseño y garantía',
            f3_canales_venta = '[\"Showroom local\", \"Facebook / Instagram Leads\", \"Recomendación de Arquitectos\"]',
            f4_estrategia_promocion = 'Catálogo digital en Instagram, alianzas con arquitectos (comisión 10%)',
            g5_costos_fijos_mensuales = 18000.00,
            g8_inversion_inicial = 120000.00
        WHERE a1_nombre_negocio LIKE '%Carpintería%'
    ");
    $stmt2->execute([
        'comp' => $competenciaMuebles,
        'bom' => $bomMuebles
    ]);

    echo "Proyectos Demo actualizados con datos JSON complejos y campos adicionales.\n";

} catch (PDOException $e) {
    echo "Error: " . $e->getMessage() . "\n";
}
