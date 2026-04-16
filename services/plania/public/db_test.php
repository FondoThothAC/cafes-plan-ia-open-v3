<?php
// db_test.php
header('Content-Type: text/plain');

$config = require_once __DIR__ . '/../config/database.php';

echo "Testing connection to {$config['host']}...\n";

try {
    $dsn = "mysql:host={$config['host']};dbname={$config['database']};charset=utf8mb4";
    $pdo = new PDO($dsn, $config['user'], $config['password'], [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION
    ]);
    echo "Connection SUCCESS!\n\n";
    
    // Check table structure
    echo "Columns in 'proyectos_negocio':\n";
    $stmt = $pdo->query("DESCRIBE proyectos_negocio");
    $columns = $stmt->fetchAll(PDO::FETCH_COLUMN);
    echo implode("\n", $columns);
    
    // Test Insert
    echo "\n\nTesting INSERT...\n";
    $testUuid = 'test-' . time();
    $sql = "INSERT INTO proyectos_negocio (uuid_usuario, a1_nombre_negocio) VALUES (:uuid, 'PROJECT TEST DB')";
    $stmt = $pdo->prepare($sql);
    $stmt->execute(['uuid' => $testUuid]);
    $id = $pdo->lastInsertId();
    echo "Insert SUCCESS! ID: $id\n";
    
} catch (Exception $e) {
    echo "ERROR: " . $e->getMessage();
}
