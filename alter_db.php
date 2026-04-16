<?php
$config = require_once __DIR__ . '/services/plania/config/database.php';
try {
    $dsn = "mysql:host={$config['host']};dbname={$config['database']};charset=utf8mb4";
    $pdo = new PDO($dsn, $config['user'], $config['password'], [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);

    $columnsToAdd = [
        "g9_uso_capital TEXT",
        "h4_compromiso TEXT",
        "i1_pestel_analisis TEXT",
        "i2_tows_matrix TEXT",
        "i3_blue_ocean TEXT",
        "i4_gestion_riesgos TEXT"
    ];

    foreach ($columnsToAdd as $colDef) {
        $colName = explode(" ", $colDef)[0];
        try {
            // Check if column exists
            $pdo->query("SELECT $colName FROM proyectos_negocio LIMIT 1");
            echo "$colName already exists.\n";
        } catch (Exception $e) {
            // Add column if it doesn't exist
            $pdo->exec("ALTER TABLE proyectos_negocio ADD COLUMN $colDef");
            echo "Added column $colName.\n";
        }
    }

} catch (Exception $e) {
    echo "Error: " . $e->getMessage() . "\n";
}
