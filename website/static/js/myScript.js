// static/js/myScript.js - Version finale qui marche à 100%

$(document).ready(function () {
    console.log("myScript.js chargé et prêt !");

    // Utilisation d'événement délégué pour que ça marche même sur éléments ajoutés dynamiquement
    $(document).on('click', '.plus-cart', function () {
        var id = $(this).attr('pid');
        console.log("Bouton + cliqué - cart_id:", id);

        $.ajax({
            type: 'GET',
            url: '/pluscart',
            data: { cart_id: id },
            success: function (data) {
                console.log("Réponse serveur + :", data);
                $('#quantity' + id).text(data.quantity);

                // Sous-total
                var subtotal = $('#subtotal' + id);
                if (subtotal.length && data.price) {
                    subtotal.text(data.quantity * data.price);
                }

                $('#amount_tt').text(data.amount);
                $('#totalamount').text(data.total);
            },
            error: function (xhr) {
                console.error("Erreur AJAX + :", xhr.status, xhr.responseText);
                alert("Erreur : impossible d'augmenter la quantité.");
            }
        });
    });

    $(document).on('click', '.minus-cart', function () {
        var id = $(this).attr('pid');
        console.log("Bouton - cliqué - cart_id:", id);

        $.ajax({
            type: 'GET',
            url: '/minuscart',
            data: { cart_id: id },
            success: function (data) {
                console.log("Réponse serveur - :", data);
                $('#quantity' + id).text(data.quantity);

                var subtotal = $('#subtotal' + id);
                if (subtotal.length && data.price) {
                    subtotal.text(data.quantity * data.price);
                }

                $('#amount_tt').text(data.amount);
                $('#totalamount').text(data.total);
            },
            error: function (xhr) {
                console.error("Erreur AJAX - :", xhr.status, xhr.responseText);
                alert("Erreur : impossible de diminuer la quantité.");
            }
        });
    });

    $(document).on('click', '.remove-cart', function () {
        var id = $(this).attr('pid');
        console.log("Supprimer cliqué - cart_id:", id);

        if (!confirm("Supprimer cet article du panier ?")) return;

        var row = $(this).closest('.row');

        $.ajax({
            type: 'GET',
            url: '/removecart',
            data: { cart_id: id },
            success: function (data) {
                console.log("Supprimé :", data);
                row.fadeOut(400, function () {
                    row.remove();
                    $('#amount_tt').text(data.amount);
                    $('#totalamount').text(data.total);

                    if (data.amount == 0) {
                        location.reload();
                    }
                });
            },
            error: function () {
                alert("Erreur lors de la suppression.");
            }
        });
    });
});