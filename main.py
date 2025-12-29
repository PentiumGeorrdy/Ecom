from website import create_app

app=create_app()

# Ajoute ces lignes pour déboguer
print("Application créée avec succès !")
print("Routes enregistrées :")
for rule in app.url_map.iter_rules():
    print(f"  {rule.endpoint} → {rule.rule} ({', '.join(rule.methods)})")

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)  # ajoute debug=True ici aussi