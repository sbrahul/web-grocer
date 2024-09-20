$(document).ready(function() {
    var table = $('#patient_medical_history').DataTable({
        // Your DataTable configuration here
    });

    // Make rows clickable
    $('#patient_medical_history tbody').on('click', 'tr', function() {
        // Get the data for the clicked row
        var rowData = table.row(this).data();

        // Construct the URL based on the row data (you can customize this)
        var targetUrl = 'https://example.com/another-page?param1=' + rowData[0] + '&param2=' + rowData[1];

        // Redirect the user to the target URL
        window.location.href = targetUrl;
    });
});

