<?php
header('Content-Type: application/json');

// --- Configuración de MySQL ---
$servername = "localhost";
$username = "root";       // Cambia esto a tu usuario de MySQL
$password = "031404";           // Cambia esto a tu contraseña de MySQL
$dbname = "ip_scanner_db";

// Crear conexión
$conn = new mysqli($servername, $username, $password, $dbname);

// Verificar conexión
if ($conn->connect_error) {
    // Si la conexión falla, devuelve un error JSON
    die(json_encode(["error" => "Conexión fallida: " . $conn->connect_error]));
}

// Consultar los datos de la tabla
$sql = "SELECT ip_address, status, scan_timestamp FROM network_scan ORDER BY ip_address ASC";
$result = $conn->query($sql);

$data = array();
if ($result->num_rows > 0) {
    // Recorrer los resultados y guardar en un array
    while($row = $result->fetch_assoc()) {
        $data[] = $row;
    }
}

// Cerrar conexión
$conn->close();

// Devolver el array de resultados como JSON
echo json_encode(["results" => $data]);
?>