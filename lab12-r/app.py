from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from property_manager import PropertyManager
from datetime import date, datetime
from functools import wraps
import os
import json
import hashlib
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SECRET_KEY'] = 'lab12-realestate-secret-2026'
pm = PropertyManager()
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Property types and statuses
PROPERTY_TYPES = ['Maison', 'Appartement', 'Villa', 'Terrain', 'Bureau', 'Commerce', 'Immeuble', 'Studio']
PROPERTY_STATUSES = ['à vendre', 'vendu', 'à louer', 'loué', 'en construction']
CONDITIONS = ['Neuf', 'Très bon', 'Bon', 'Moyen', 'Rénové', 'À rénover']
AGENTS = ['Propriétaire', 'Agence', 'Agent immobilier']
FEATURES_LIST = ['Parking', 'Jardin', 'Balcon', 'Terrasse', 'Climatisation', 'Chauffage', 'Internet', 'Ascenseur', 'Sécurité 24/7', 'Piscine']

# Authentication credentials
ADMIN_USERNAME = os.getenv('LAB12_ADMIN_USER', 'admin')
ADMIN_PASSWORD = os.getenv('LAB12_ADMIN_PASS', 'admin123')

class UserManager:
    """Gestionnaire des utilisateurs avec stockage JSON.
    
    Cette classe gère l'inscription, l'authentification et les favoris des utilisateurs.
    Les données sont stockées dans un fichier JSON pour la persistance.
    Les mots de passe sont hashés avec SHA-256 pour la sécurité.
    """
    
    def __init__(self, data_dir='data'):
        """Initialise le gestionnaire d'utilisateurs.
        
        Args:
            data_dir (str): Répertoire où stocker le fichier users.json
        """
        self.users_file = os.path.join(data_dir, 'users.json')
        os.makedirs(data_dir, exist_ok=True)
        self._load_users()
    
    def _load_users(self):
        """Charge les utilisateurs depuis le fichier JSON."""
        if os.path.exists(self.users_file):
            try:
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    self.users = json.load(f)
            except:
                self.users = {}
        else:
            self.users = {}
            self._save_users()
    
    def _save_users(self):
        """Sauvegarde les utilisateurs dans le fichier JSON."""
        with open(self.users_file, 'w', encoding='utf-8') as f:
            json.dump(self.users, f, indent=2, ensure_ascii=False)
    
    def hash_password(self, password):
        """Hash le mot de passe pour le stockage sécurisé.
        
        Args:
            password (str): Mot de passe en clair
            
        Returns:
            str: Hash SHA-256 du mot de passe
        """
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, username, password, email):
        """Inscrit un nouvel utilisateur.
        
        Args:
            username (str): Nom d'utilisateur unique
            password (str): Mot de passe
            email (str): Email unique
            
        Returns:
            tuple: (succès: bool, message: str)
        """
        if username in self.users:
            return False, "Nom d'utilisateur déjà pris"
        
        # Vérifier si l'email est déjà utilisé
        for user_data in self.users.values():
            if user_data.get('email') == email:
                return False, "Email déjà utilisé"
        
        self.users[username] = {
            'password': self.hash_password(password),
            'email': email,
            'created_at': str(date.today()),
            'favorites': []
        }
        self._save_users()
        return True, "Utilisateur créé avec succès"
    
    def authenticate_user(self, username, password):
        """Authentifie un utilisateur.
        
        Args:
            username (str): Nom d'utilisateur
            password (str): Mot de passe
            
        Returns:
            dict or None: Données utilisateur si authentification réussie, None sinon
        """
        user_data = self.users.get(username)
        if user_data and user_data['password'] == self.hash_password(password):
            return user_data
        return None
    
    def get_user_favorites(self, username):
        """Récupère les favoris d'un utilisateur.
        
        Args:
            username (str): Nom d'utilisateur
            
        Returns:
            list: Liste des IDs des biens favoris
        """
        user_data = self.users.get(username)
        return user_data.get('favorites', []) if user_data else []
    
    def update_user_favorites(self, username, favorites):
        """Met à jour les favoris d'un utilisateur.
        
        Args:
            username (str): Nom d'utilisateur
            favorites (set or list): Ensemble ou liste des IDs favoris
            
        Returns:
            bool: True si la mise à jour a réussi
        """
        if username in self.users:
            self.users[username]['favorites'] = list(favorites)
            self._save_users()
            return True
        return False

# Initialisation du gestionnaire d'utilisateurs
um = UserManager()


def get_favorite_ids():
    """Return user's favorite property ids from session."""
    # Pour les utilisateurs connectés, récupérer depuis le UserManager
    username = session.get('username')
    if username:
        return set(um.get_user_favorites(username))
    # Pour les visiteurs, utiliser la session temporaire
    return set(session.get('favorite_properties', []))


def render_user_listing(template_name, properties, **kwargs):
    """Render user pages with shared context (favorites + user navigation)."""
    return render_template(
        template_name,
        properties=properties,
        favorite_ids=get_favorite_ids(),
        is_user_view=True,
        **kwargs
    )


def normalize_image_list(images_value):
    """Ensure image data is always a mutable list of dict entries."""
    if not isinstance(images_value, list):
        return []
    return [img for img in images_value if isinstance(img, dict)]


def is_admin_authenticated():
    """Check whether current session is authenticated as admin."""
    return bool(session.get('is_admin'))


def is_user_authenticated():
    """Check whether current session is authenticated as user."""
    return bool(session.get('username'))


def is_safe_next_url(next_url):
    """Allow only local relative paths for post-login redirects."""
    return bool(next_url) and next_url.startswith('/') and not next_url.startswith('//')


def admin_required(view_func):
    """Protect admin routes behind authentication."""
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not is_admin_authenticated():
            flash('Connexion administrateur requise.', 'error')
            return redirect(url_for('admin_login', next=request.path))
        return view_func(*args, **kwargs)
    return wrapper


def user_required(view_func):
    """Protect user routes behind authentication."""
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not is_user_authenticated():
            flash('Connexion utilisateur requise.', 'error')
            return redirect(url_for('user_login', next=request.path))
        return view_func(*args, **kwargs)
    return wrapper

@app.route('/')
def index():
    """User home page - list all properties"""
    properties = pm.get_all_properties()
    return render_user_listing('user_index.html', properties)


@app.route('/admin')
@admin_required
def admin_index():
    """Admin home page - list all properties"""
    properties = pm.get_all_properties()
    return render_template('index.html', properties=properties)


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page."""
    if is_admin_authenticated():
        return redirect(url_for('admin_index'))

    next_url = request.args.get('next') or request.form.get('next') or ''
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password') or ''

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['is_admin'] = True
            flash('Connexion admin reussie.', 'success')
            if is_safe_next_url(next_url):
                return redirect(next_url)
            return redirect(url_for('admin_index'))

        flash('Identifiants admin invalides.', 'error')

    return render_template('admin_login.html', next_url=next_url, is_user_view=True)


@app.route('/admin/logout', methods=['POST'])
def admin_logout():
    """End admin session."""
    session.pop('is_admin', None)
    flash('Deconnexion admin effectuee.', 'success')
    return redirect(url_for('index'))


@app.route('/user/login', methods=['GET', 'POST'])
def user_login():
    """Page de connexion utilisateur."""
    if is_user_authenticated():
        return redirect(url_for('index'))

    next_url = request.args.get('next') or request.form.get('next') or ''
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password') or ''

        user_data = um.authenticate_user(username, password)
        if user_data:
            session['username'] = username
            flash('Connexion utilisateur réussie.', 'success')
            if is_safe_next_url(next_url):
                return redirect(next_url)
            return redirect(url_for('index'))

        flash('Identifiants utilisateur invalides.', 'error')

    return render_template('user_login.html', next_url=next_url, is_user_view=True)


@app.route('/user/register', methods=['GET', 'POST'])
def user_register():
    """Page d'inscription utilisateur.
    
    Permet aux visiteurs de créer un compte utilisateur.
    Valide les données et crée un nouvel utilisateur dans le système.
    Redirige vers la page d'accueil après inscription réussie.
    """
    if is_user_authenticated():
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password') or ''
        email = (request.form.get('email') or '').strip()

        if not username or not password or not email:
            flash('Tous les champs sont requis.', 'error')
        elif len(password) < 6:
            flash('Le mot de passe doit contenir au moins 6 caractères.', 'error')
        else:
            success, message = um.register_user(username, password, email)
            if success:
                session['username'] = username
                flash('Inscription réussie ! Bienvenue.', 'success')
                return redirect(url_for('index'))
            else:
                flash(message, 'error')

    return render_template('user_register.html', is_user_view=True)


@app.route('/user/logout', methods=['POST'])
def user_logout():
    """Déconnexion utilisateur."""
    session.pop('username', None)
    flash('Déconnexion utilisateur effectuée.', 'success')
    return redirect(url_for('index'))


@app.route('/login')
def login_choice():
    """Unified login chooser page (user default, admin optional)."""
    return render_template('login_choice.html', is_user_view=True)

@app.route('/add', methods=['GET', 'POST'])
@admin_required
def add_property():
    """Add a new property"""
    if request.method == 'POST':
        try:
            features = request.form.getlist('features')
            
            # Handle image uploads
            images = []
            if 'images' in request.files:
                uploaded_files = request.files.getlist('images')
                for file in uploaded_files:
                    if file and file.filename:
                        # Validate file type
                        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
                        safe_name = secure_filename(file.filename)
                        if safe_name and '.' in safe_name and safe_name.rsplit('.', 1)[1].lower() in allowed_extensions:
                            # Save file
                            filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{safe_name}"
                            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                            file.save(file_path)
                            images.append({'filename': filename, 'alt': safe_name})
            
            property_data = {
                'title': request.form.get('title'),
                'description': request.form.get('description'),
                'type': request.form.get('type'),
                'status': request.form.get('status'),
                'price': {
                    'amount': request.form.get('price'),
                    'currency': 'DZD'
                },
                'location': {
                    'street': request.form.get('street'),
                    'city': request.form.get('city'),
                    'zipCode': request.form.get('zipCode'),
                    'province': request.form.get('province'),
                    'country': request.form.get('country', 'Algérie'),
                    'latitude': request.form.get('latitude') or '0',
                    'longitude': request.form.get('longitude') or '0'
                },
                'details': {
                    'surface': request.form.get('surface'),
                    'landArea': request.form.get('landArea') or None,
                    'rooms': request.form.get('rooms'),
                    'bathrooms': request.form.get('bathrooms'),
                    'kitchens': request.form.get('kitchens'),
                    'floors': request.form.get('floors') or '1',
                    'yearBuilt': request.form.get('yearBuilt') or str(date.today().year),
                    'condition': request.form.get('condition')
                },
                'features': features if features else [],
                'contact': {
                    'name': request.form.get('contactName'),
                    'email': request.form.get('contactEmail'),
                    'phone': request.form.get('contactPhone'),
                    'agentType': request.form.get('agentType')
                },
                'dateAdded': str(date.today()),
                'images': images
            }
            
            success, message = pm.add_property(property_data)
            if success:
                flash(message, 'success')
                return redirect(url_for('admin_index'))
            else:
                flash(message, 'error')
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
    
    return render_template('add_property.html', 
                         property_types=PROPERTY_TYPES,
                         statuses=PROPERTY_STATUSES,
                         conditions=CONDITIONS,
                         agents=AGENTS,
                         features=FEATURES_LIST)

@app.route('/property/<prop_id>')
@admin_required
def view_property(prop_id):
    """View property details"""
    prop = pm.get_property(prop_id)
    if not prop:
        flash('Property not found', 'error')
        return redirect(url_for('admin_index'))
    return render_template('view_property.html', prop=prop)

@app.route('/edit/<prop_id>', methods=['GET', 'POST'])
@admin_required
def edit_property(prop_id):
    """Edit a property"""
    prop = pm.get_property(prop_id)
    if not prop:
        flash('Property not found', 'error')
        return redirect(url_for('admin_index'))
    
    if request.method == 'POST':
        try:
            features = request.form.getlist('features')
            
            # Handle image uploads
            images = normalize_image_list(prop.get('images'))
            if 'images' in request.files:
                uploaded_files = request.files.getlist('images')
                for file in uploaded_files:
                    if file and file.filename:
                        # Validate file type
                        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
                        safe_name = secure_filename(file.filename)
                        if safe_name and '.' in safe_name and safe_name.rsplit('.', 1)[1].lower() in allowed_extensions:
                            # Save file
                            filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{safe_name}"
                            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                            file.save(file_path)
                            images.append({'filename': filename, 'alt': safe_name})
            
            updated_data = {
                'title': request.form.get('title'),
                'description': request.form.get('description'),
                'type': request.form.get('type'),
                'status': request.form.get('status'),
                'price': {
                    'amount': request.form.get('price'),
                    'currency': 'DZD'
                },
                'location': {
                    'street': request.form.get('street'),
                    'city': request.form.get('city'),
                    'zipCode': request.form.get('zipCode'),
                    'province': request.form.get('province'),
                    'country': request.form.get('country', 'Algérie'),
                    'latitude': request.form.get('latitude') or '0',
                    'longitude': request.form.get('longitude') or '0'
                },
                'details': {
                    'surface': request.form.get('surface'),
                    'landArea': request.form.get('landArea') or None,
                    'rooms': request.form.get('rooms'),
                    'bathrooms': request.form.get('bathrooms'),
                    'kitchens': request.form.get('kitchens'),
                    'floors': request.form.get('floors') or '1',
                    'yearBuilt': request.form.get('yearBuilt'),
                    'condition': request.form.get('condition')
                },
                'features': features if features else [],
                'contact': {
                    'name': request.form.get('contactName'),
                    'email': request.form.get('contactEmail'),
                    'phone': request.form.get('contactPhone'),
                    'agentType': request.form.get('agentType')
                },
                'dateAdded': prop.get('dateAdded'),
                'images': images
            }
            
            success, message = pm.update_property(prop_id, updated_data)
            if success:
                flash(message, 'success')
                return redirect(url_for('view_property', prop_id=prop_id))
            else:
                flash(message, 'error')
        except Exception as e:
            flash(f'Error: {str(e)}', 'error')
    
    return render_template('edit_property.html',
                         prop=prop,
                         property_types=PROPERTY_TYPES,
                         statuses=PROPERTY_STATUSES,
                         conditions=CONDITIONS,
                         agents=AGENTS,
                         features=FEATURES_LIST)

@app.route('/delete/<prop_id>', methods=['POST'])
@admin_required
def delete_property(prop_id):
    """Delete a property"""
    success, message = pm.delete_property(prop_id)
    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')
    return redirect(url_for('admin_index'))


@app.route('/user/property/<prop_id>')
def user_view_property(prop_id):
    """User property detail page (read-only + favorite action)."""
    prop = pm.get_property(prop_id)
    if not prop:
        flash('Property not found', 'error')
        return redirect(url_for('index'))
    return render_template(
        'user_view_property.html',
        prop=prop,
        favorite_ids=get_favorite_ids(),
        is_user_view=True
    )


@app.route('/user/favorites')
@user_required
def user_favorites():
    """List user's favorite properties."""
    favorites = get_favorite_ids()
    properties = [prop for prop in pm.get_all_properties() if prop.get('id') in favorites]
    return render_user_listing('user_index.html', properties, favorites_page=True)


@app.route('/user/favorite/<prop_id>', methods=['POST'])
@user_required
def toggle_favorite(prop_id):
    """Toggle favorite status for a property."""
    prop = pm.get_property(prop_id)
    if not prop:
        flash('Property not found', 'error')
        return redirect(url_for('index'))

    username = session.get('username')
    favorites = set(get_favorite_ids())
    
    if prop_id in favorites:
        favorites.remove(prop_id)
        flash('Bien retiré des favoris.', 'success')
    else:
        favorites.add(prop_id)
        flash('Bien ajouté aux favoris.', 'success')

    # Sauvegarder les favoris selon le type d'utilisateur
    if username:
        # Utilisateur connecté - sauvegarder dans UserManager
        um.update_user_favorites(username, favorites)
    else:
        # Visiteur - sauvegarder dans la session
        session['favorite_properties'] = list(favorites)
    
    return redirect(request.referrer or url_for('index'))

@app.route('/search')
def search():
    """Search for properties (user view)."""
    query = request.args.get('q', '')
    if query:
        properties = pm.search_properties(query)
    else:
        properties = []
    return render_user_listing('user_search.html', properties, query=query)


@app.route('/admin/search')
@admin_required
def admin_search():
    """Search for properties (admin view)."""
    query = request.args.get('q', '')
    if query:
        properties = pm.search_properties(query)
    else:
        properties = []
    return render_template('search.html', properties=properties, query=query)

@app.route('/filter/type/<prop_type>')
def filter_type(prop_type):
    """Filter properties by type (user view)."""
    properties = pm.filter_by_type(prop_type)
    return render_user_listing('user_filter.html', properties, filter_name=f"Type: {prop_type}", filter_value=prop_type)


@app.route('/admin/filter/type/<prop_type>')
@admin_required
def admin_filter_type(prop_type):
    """Filter properties by type (admin view)."""
    properties = pm.filter_by_type(prop_type)
    return render_template('filter.html', properties=properties, filter_name=f"Type: {prop_type}", filter_value=prop_type)

@app.route('/filter/status/<status>')
def filter_status(status):
    """Filter properties by status (user view)."""
    properties = pm.filter_by_status(status)
    return render_user_listing('user_filter.html', properties, filter_name=f"Status: {status}", filter_value=status)


@app.route('/admin/filter/status/<status>')
@admin_required
def admin_filter_status(status):
    """Filter properties by status (admin view)."""
    properties = pm.filter_by_status(status)
    return render_template('filter.html', properties=properties, filter_name=f"Status: {status}", filter_value=status)


@app.route('/user_filter')
def user_filter_properties():
    """General filter route for category and price filtering (user view)."""
    category = (request.args.get('category') or '').strip()
    min_price = request.args.get('min_price')
    max_price = request.args.get('max_price')

    if category and category != 'prix':
        properties = pm.filter_by_type(category)
        filter_name = f"Categorie: {category}"
        filter_value = category
    elif min_price or max_price:
        min_value = float(min_price) if min_price else 0
        max_value = float(max_price) if max_price else 999999999
        properties = pm.filter_by_price_range(min_value, max_value)
        filter_name = f"Prix: {min_value:,.0f} - {max_value:,.0f} DZD"
        filter_value = f"{min_value}-{max_value}"
    else:
        properties = pm.get_all_properties()
        filter_name = "Tous les biens"
        filter_value = ""

    return render_user_listing('user_filter.html', properties, filter_name=filter_name, filter_value=filter_value)


@app.route('/filter')
def filter_properties():
    """General filter route for category and price filtering (admin view)."""
    category = (request.args.get('category') or '').strip()
    min_price = request.args.get('min_price')
    max_price = request.args.get('max_price')

    if category and category != 'prix':
        properties = pm.filter_by_type(category)
        filter_name = f"Categorie: {category}"
        filter_value = category
    elif min_price or max_price:
        min_value = float(min_price) if min_price else 0
        max_value = float(max_price) if max_price else 999999999
        properties = pm.filter_by_price_range(min_value, max_value)
        filter_name = f"Prix: {min_value:,.0f} - {max_value:,.0f} DZD"
        filter_value = f"{min_value}-{max_value}"
    else:
        properties = pm.get_all_properties()
        filter_name = "Tous les biens"
        filter_value = ""

    return render_template('filter.html', properties=properties, filter_name=filter_name, filter_value=filter_value)

@app.route('/filter/price')
def filter_price():
    """Filter properties by price range"""
    min_price = request.args.get('min_price', '0', type=float)
    max_price = request.args.get('max_price', '999999999', type=float)
    properties = pm.filter_by_price_range(min_price, max_price)
    return render_template(
        'filter.html',
        properties=properties,
        filter_name=f"Prix: {min_price:,.0f} - {max_price:,.0f} DZD",
        filter_value=f"{min_price}-{max_price}"
    )

@app.route('/technical-sheet/<prop_id>')
def technical_sheet(prop_id):
    """Affiche la fiche technique d'un bien immobilier.
    
    Cette page est optimisée pour l'impression et s'affiche dans un nouvel onglet.
    Accessible par les utilisateurs et administrateurs.
    """
    prop = pm.get_property(prop_id)
    if not prop:
        flash('Bien immobilier non trouvé', 'error')
        return redirect(url_for('index'))
    
    return render_template('technical_sheet.html', prop=prop)

@app.route('/stats')
@admin_required
def stats():
    """Statistics page - Admin only"""
    statistics = pm.get_statistics()
    return render_template('stats.html', stats=statistics)

@app.route('/api/properties')
def api_get_properties():
    """API endpoint - get all properties as XML"""
    xml_data = pm.export_xml()
    return app.response_class(response=xml_data, mimetype='application/xml')

@app.route('/api/property/<prop_id>')
def api_get_property(prop_id):
    """API endpoint - get single property"""
    prop = pm.get_property(prop_id)
    if prop:
        return jsonify(prop)
    return jsonify({'error': 'Property not found'}), 404

@app.route('/api/schema')
def api_get_schema():
    """API endpoint - get XSD schema"""
    schema = pm.get_schema()
    return app.response_class(response=schema, mimetype='application/xml')

@app.route('/api/stats')
def api_stats():
    """API endpoint - get statistics"""
    stats = pm.get_statistics()
    return jsonify(stats)

@app.route('/delete_image/<prop_id>/<filename>', methods=['POST'])
@admin_required
def delete_image(prop_id, filename):
    """Delete a specific image from a property"""
    try:
        prop = pm.get_property(prop_id)
        if not prop:
            return jsonify({'success': False, 'message': 'Property not found'}), 404
        
        # Remove image from property data
        images = normalize_image_list(prop.get('images'))
        images = [img for img in images if img.get('filename') != filename]
        
        # Update property
        updated_data = prop.copy()
        updated_data['images'] = images
        
        success, message = pm.update_property(prop_id, updated_data)
        if success:
            # Delete physical file
            file_path = os.path.join(app.root_path, 'static', 'uploads', filename)
            if os.path.exists(file_path):
                os.remove(file_path)
            return jsonify({'success': True, 'message': 'Image supprimée'})
        else:
            return jsonify({'success': False, 'message': message}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=True, port=5002)
