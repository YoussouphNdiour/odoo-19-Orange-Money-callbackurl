# Installation Orange Money sur le Serveur

## 🔧 Prérequis

### 1. Installer la Dépendance Python
```bash
# Sur le serveur, en tant qu'utilisateur odoo
pip3 install cryptography>=3.4.8
```

Ou si vous utilisez un environnement virtuel Odoo:
```bash
# Activer l'environnement virtuel
source /path/to/odoo-venv/bin/activate
pip install cryptography>=3.4.8
```

## 📦 Installation du Module

### 1. Copier le Module sur le Serveur
```bash
# Depuis votre machine locale
scp -r /Users/yusper/Downloads/odoo-19.0/addons/payment_orange_money user@as-shafi.com:/path/to/odoo/addons/
```

Ou via Git:
```bash
cd /path/to/odoo/addons/
git clone <votre-repo> payment_orange_money
```

### 2. Vérifier les Permissions
```bash
# Sur le serveur
chown -R odoo:odoo /path/to/odoo/addons/payment_orange_money
chmod -R 755 /path/to/odoo/addons/payment_orange_money
```

### 3. Redémarrer Odoo
```bash
sudo systemctl restart odoo
# ou
sudo service odoo restart
```

### 4. Installer le Module
1. Aller sur https://as-shafi.com
2. Se connecter en tant qu'administrateur
3. **Apps** → **Update Apps List**
4. Rechercher "**Orange Money**"
5. Cliquer sur **Install**

## ⚙️ Configuration

### Configuration du Provider
1. Aller à: **Comptabilité** → **Configuration** → **Fournisseurs de Paiement**
2. Trouver "**Orange Money**" et cliquer pour ouvrir
3. Remplir les informations:

```
État: Activé (Production)

API Base URL: https://api.orange-sonatel.com

Client ID: 6169a61e-d6bb-48be-b899-0f9dbfe78b05

Client Secret: 3e5833e0-3151-449a-800c-4a322d7d268b

Merchant Code: 536639

Merchant MSISDN: 771233765

PIN Code: 0000 (À CHANGER EN PRODUCTION!)
```

4. Cliquer sur **Test Connection** pour vérifier
5. Cocher **Publié** pour rendre visible aux clients

### ⚠️ IMPORTANT - Sécurité Production

1. **Changer le PIN par défaut**:
   - Le PIN `0000` est un PIN de test
   - Utilisez votre vrai PIN Orange Money en production

2. **Vérifier l'URL de l'API**:
   - Sandbox: `https://api.sandbox.orange-sonatel.com`
   - **Production: `https://api.orange-sonatel.com`** ✅

3. **Configurer le Webhook** (optionnel):
   - URL sera affichée dans la configuration
   - Format: `https://as-shafi.com/payment/orange_money/webhook`
   - Peut nécessiter d'être enregistrée auprès d'Orange Money

## 🧪 Tester le Module

### Test Rapide
1. Créer une commande de vente de test
2. Générer une facture
3. Cliquer sur "Enregistrer un paiement"
4. Sélectionner "Orange Money"
5. Cliquer sur "Confirmer"
6. Vous devriez être redirigé vers une page avec un QR code
7. Scanner le QR code avec l'app Orange Money

### Vérifier les Logs
```bash
# Sur le serveur
tail -f /var/log/odoo/odoo.log | grep "Orange Money"
```

## 🔍 Dépannage

### Erreur: ModuleNotFoundError: No module named 'cryptography'
**Solution**: Installer cryptography
```bash
pip3 install cryptography
sudo systemctl restart odoo
```

### Erreur: AssertionError: Element odoo has extra content
**Solution**: Cette erreur a été corrigée dans la dernière version. Assurez-vous d'avoir la dernière version du module.

### Erreur de Connexion API
**Solution**:
- Vérifier les credentials (Client ID, Secret)
- Vérifier l'URL de l'API
- Vérifier que le serveur peut accéder à internet
- Vérifier les logs Odoo

### Le QR Code ne s'affiche pas
**Solution**:
- Vérifier que l'API répond correctement
- Vérifier les logs pour voir si la génération du QR code réussit
- Vérifier que le Merchant Code est correct

### Transaction bloquée en "Pending"
**Solution**:
- Le cron job vérifie automatiquement toutes les 5 minutes
- Vous pouvez activer le cron manuellement: **Paramètres** → **Technique** → **Automation** → **Actions Planifiées** → "Orange Money: Check Pending Transactions"
- Ou attendre la notification webhook d'Orange Money

## 📊 Monitoring

### Vérifier le Statut du Module
```bash
# Logs en temps réel
tail -f /var/log/odoo/odoo.log | grep -i "orange"

# Vérifier le cron job
# Dans Odoo: Paramètres → Technique → Automation → Actions Planifiées
# Rechercher: "Orange Money: Check Pending Transactions"
```

### Statistiques des Transactions
```sql
-- Connexion à PostgreSQL
sudo -u postgres psql <nom_base_odoo>

-- Nombre de transactions Orange Money
SELECT state, COUNT(*)
FROM payment_transaction
WHERE provider_code = 'orange_money'
GROUP BY state;

-- Dernières transactions
SELECT reference, state, amount, create_date
FROM payment_transaction
WHERE provider_code = 'orange_money'
ORDER BY create_date DESC
LIMIT 10;
```

## 📞 Support

- **Module**: Créer une issue sur le repository
- **API Orange Money**: partenaires.orangemoney@orange-sonatel.com
- **Documentation API**: https://developers.orange-sonatel.com

## ✅ Checklist d'Installation

- [ ] Cryptography installé
- [ ] Module copié sur le serveur
- [ ] Permissions correctes
- [ ] Odoo redémarré
- [ ] Module installé via l'interface
- [ ] Configuration complétée
- [ ] Test de connexion réussi
- [ ] PIN changé (pour production)
- [ ] Provider publié
- [ ] Test de paiement effectué
- [ ] Logs vérifiés

---

**Version du Module**: 1.0
**Compatible avec**: Odoo 19.0
**Dernière mise à jour**: 2025-11-17
