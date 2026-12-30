import os, uuid
from functools import wraps
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'change-this-development-secret')
app.config['MAX_CONTENT_LENGTH'] = 4 * 1024 * 1024
SUPABASE_URL = os.getenv('SUPABASE_URL', '')
SUPABASE_KEY = os.getenv('SUPABASE_SERVICE_ROLE_KEY', '')
sb = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY and 'YOUR-' not in SUPABASE_URL else None
ALLOWED = {'jpg','jpeg','png','webp'}

# Database helpers: all persistent records are stored in Supabase Postgres.
def db():
    if sb is None:
        raise RuntimeError('Supabase is not configured. Copy .env.example to .env and add your project URL and service-role key.')
    return sb

def rows(table, **filters):
    q = db().table(table).select('*')
    for key, value in filters.items(): q = q.eq(key, value)
    return q.execute().data or []

def one(table, ident):
    data = db().table(table).select('*').eq('id', ident).limit(1).execute().data
    return data[0] if data else None

def current_user(): return session.get('user')
def login_required(fn):
    @wraps(fn)
    def wrapped(*a, **kw):
        if not current_user(): flash('Please log in to continue.', 'error'); return redirect(url_for('login'))
        return fn(*a, **kw)
    return wrapped

def role_required(*roles):
    def deco(fn):
        @wraps(fn)
        @login_required
        def wrapped(*a, **kw):
            if current_user()['role'] not in roles: abort(403)
            return fn(*a, **kw)
        return wrapped
    return deco

def save_image(field, folder):
    f = request.files.get(field)
    if not f or not f.filename: return None
    ext = f.filename.rsplit('.',1)[-1].lower()
    if ext not in ALLOWED: raise ValueError('Upload a JPG, PNG, or WebP image.')
    name = f'{uuid.uuid4().hex}.{ext}'
    dest = Path(app.root_path) / 'static' / 'uploads' / folder
    dest.mkdir(parents=True, exist_ok=True)
    f.save(dest / secure_filename(name))
    return f'uploads/{folder}/{name}'

def public_image(path, fallback):
    return url_for('static', filename=path) if path else url_for('static', filename=fallback)

@app.context_processor
def inject_globals():
    return {'me': current_user(), 'img_url': public_image, 'lang': session.get('lang','en'), 'lang_names': {'en':'English','si':'සිංහල','ta':'தமிழ்'}}

@app.route('/language/<code>')
def language(code):
    if code in ('en','si','ta'): session['lang'] = code
    return redirect(request.referrer or url_for('home'))

@app.route('/')
@app.route('/index.php')
def home():
    fabrics = db().table('fabric_listings').select('*, users(name)').eq('is_active', True).order('created_at', desc=True).limit(3).execute().data if sb else []
    products = db().table('products').select('*, users(name)').eq('is_active', True).order('created_at', desc=True).limit(3).execute().data if sb else []
    for x in fabrics: x['tailor_name'] = (x.get('users') or {}).get('name','')
    for x in products: x['maker_name'] = (x.get('users') or {}).get('name','')
    return render_template('home.html', title='Home', fabrics=fabrics, products=products)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        d = request.form; errors=[]
        name=d.get('name','').strip(); email=d.get('email','').strip().lower(); phone=d.get('phone','').strip(); location=d.get('location','').strip(); role=d.get('role','buyer'); password=d.get('password','')
        if not all([name,email,phone,location]): errors.append('Complete all required fields.')
        if role not in ('tailor','maker','buyer'): errors.append('Choose a valid account type.')
        if len(password)<8: errors.append('Password must contain at least 8 characters.')
        if password != d.get('confirm_password'): errors.append('Passwords do not match.')
        if not errors:
            try:
                db().table('users').insert({'name':name,'email':email,'phone':phone,'location':location,'password_hash':generate_password_hash(password),'role':role}).execute()
                flash('Account created. Please log in.', 'success'); return redirect(url_for('login'))
            except Exception: errors.append('That email may already be registered, or the database is not configured.')
        return render_template('auth.html', title='Create account', mode='register', errors=errors, values=d)
    return render_template('auth.html', title='Create account', mode='register', errors=[], values={})

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        try:
            found = db().table('users').select('*').eq('email',request.form.get('email','').strip().lower()).limit(1).execute().data
            if found and check_password_hash(found[0]['password_hash'], request.form.get('password','')):
                u=found[0]; session['user']={k:u[k] for k in ('id','name','email','role','location')}; return redirect(url_for('dashboard'))
        except Exception: flash('Cannot connect to Supabase. Check your .env settings.', 'error')
        else: flash('Email or password is incorrect.', 'error')
    return render_template('auth.html', title='Log in', mode='login', errors=[], values={})

@app.route('/logout')
def logout(): session.clear(); flash('You have logged out.', 'success'); return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    u=current_user(); stats={}
    try:
        if u['role']=='tailor':
            stats['listings']=len(rows('fabric_listings',tailor_id=u['id'])); stats['requests']=len(db().table('fabric_requests').select('id,fabric_listings!inner(tailor_id)').eq('fabric_listings.tailor_id',u['id']).eq('status','pending').execute().data)
        elif u['role']=='maker': stats['products']=len(rows('products',maker_id=u['id'])); stats['requests']=len(rows('fabric_requests',maker_id=u['id']))
        elif u['role']=='admin': stats['users']=len(rows('users')); stats['listings']=len(rows('fabric_listings'))
        else: stats['orders']=len(rows('product_orders',buyer_id=u['id']))
    except Exception: pass
    return render_template('dashboard.html', title='Dashboard', stats=stats)

@app.route('/fabrics')
def fabrics():
    q=request.args.get('q','').strip(); material=request.args.get('material','')
    data=db().table('fabric_listings').select('*, users(name)').eq('is_active',True).gt('remaining_pieces',0).order('created_at',desc=True).execute().data if sb else []
    if q: data=[x for x in data if q.lower() in ' '.join(str(x.get(k,'')) for k in ('title','material','color','location')).lower()]
    if material: data=[x for x in data if x.get('material')==material]
    for x in data: x['tailor_name']=(x.get('users') or {}).get('name','')
    return render_template('fabrics.html',title='Fabric scraps',items=data,q=q,material=material)

@app.route('/fabric/<int:ident>')
def fabric_detail(ident):
    item=db().table('fabric_listings').select('*, users(name)').eq('id',ident).limit(1).execute().data if sb else []
    if not item: abort(404)
    x=item[0]; x['tailor_name']=(x.get('users') or {}).get('name','')
    return render_template('fabric_detail.html',title=x['title'],item=x)

@app.route('/fabric/new',methods=['GET','POST'])
@app.route('/fabric/<int:ident>/edit',methods=['GET','POST'])
@role_required('tailor')
def fabric_form(ident=None):
    item=one('fabric_listings',ident) if ident else None
    if ident and (not item or item['tailor_id']!=current_user()['id']): abort(404)
    if request.method=='POST':
        d=request.form
        try:
            total=int(d.get('total_pieces',0)); used=(item['total_pieces']-item['remaining_pieces']) if item else 0
            payload={'title':d['title'].strip(),'material':d['material'],'color':d['color'].strip(),'condition_label':d.get('condition_label','good'),'length_cm':float(d['length_cm']),'width_cm':float(d['width_cm']),'total_pieces':total,'remaining_pieces':total-used,'price_per_piece':float(d.get('price_per_piece',0)),'location':d['location'].strip(),'description':d['description'].strip(),'is_active':d.get('is_active')=='1' if item else True}
            if total<1 or total<used or payload['length_cm']<=0 or payload['width_cm']<=0 or payload['price_per_piece']<0: raise ValueError('Enter valid sizes, quantity and price.')
            image=save_image('image','fabrics')
            if image: payload['image_path']=image
            if item: db().table('fabric_listings').update(payload).eq('id',ident).eq('tailor_id',current_user()['id']).execute()
            else: payload['tailor_id']=current_user()['id']; db().table('fabric_listings').insert(payload).execute()
            flash('Fabric listing saved.','success'); return redirect(url_for('my_fabrics'))
        except Exception as e: flash(str(e) if isinstance(e,ValueError) else 'Could not save listing. Check Supabase settings and form fields.','error')
    return render_template('fabric_form.html',title='Fabric listing',item=item)

@app.route('/my-fabrics')
@role_required('tailor')
def my_fabrics():
    items=db().table('fabric_listings').select('*').eq('tailor_id',current_user()['id']).order('created_at',desc=True).execute().data
    return render_template('my_fabrics.html',title='My fabric listings',items=items)

@app.post('/fabric/<int:ident>/toggle')
@role_required('tailor')
def fabric_toggle(ident):
    x=one('fabric_listings',ident)
    if not x or x['tailor_id']!=current_user()['id']: abort(404)
    db().table('fabric_listings').update({'is_active':not x['is_active']}).eq('id',ident).execute(); flash('Listing status updated.','success'); return redirect(url_for('my_fabrics'))

@app.post('/fabric/<int:ident>/request')
@role_required('maker')
def fabric_request(ident):
    x=one('fabric_listings',ident); qty=int(request.form.get('quantity',0)); note=request.form.get('note','').strip()
    if not x or x['tailor_id']==current_user()['id'] or not x['is_active'] or qty<1 or qty>x['remaining_pieces']:
        flash('This listing is not available for that quantity.','error'); return redirect(url_for('fabric_detail',ident=ident))
    existing=db().table('fabric_requests').select('id').eq('listing_id',ident).eq('maker_id',current_user()['id']).eq('status','pending').execute().data
    if existing: flash('You already have a pending request for this listing.','error')
    else: db().table('fabric_requests').insert({'listing_id':ident,'maker_id':current_user()['id'],'quantity':qty,'note':note,'status':'pending'}).execute(); flash('Fabric request sent.','success')
    return redirect(url_for('requests'))

@app.route('/requests')
@role_required('maker','tailor')
def requests():
    u=current_user()
    if u['role']=='maker': data=db().table('fabric_requests').select('*, fabric_listings(title,location,tailor_id), users!fk_request_maker(name)').eq('maker_id',u['id']).order('created_at',desc=True).execute().data
    else: data=db().table('fabric_requests').select('*, fabric_listings!inner(title,location,tailor_id), users!fk_request_maker(name)').eq('fabric_listings.tailor_id',u['id']).order('created_at',desc=True).execute().data
    return render_template('requests.html',title='Fabric requests',items=data)

@app.post('/request/<int:ident>/<action>')
@login_required
def request_action(ident,action):
    r=one('fabric_requests',ident); u=current_user()
    if not r: abort(404)
    listing=one('fabric_listings',r['listing_id'])
    if action in ('approve','reject') and u['role']=='tailor' and listing['tailor_id']==u['id'] and r['status']=='pending':
        if action=='approve':
            if listing['remaining_pieces']<r['quantity']: flash('Not enough pieces remain.','error'); return redirect(url_for('requests'))
            remaining=listing['remaining_pieces']-r['quantity']; db().table('fabric_listings').update({'remaining_pieces':remaining,'is_active':remaining>0}).eq('id',listing['id']).execute()
        db().table('fabric_requests').update({'status':'approved' if action=='approve' else 'rejected'}).eq('id',ident).execute(); flash('Request updated.','success')
    elif action=='collected' and u['role']=='maker' and r['maker_id']==u['id'] and r['status']=='approved':
        db().table('fabric_requests').update({'status':'collected'}).eq('id',ident).execute(); flash('Collection marked complete.','success')
    else: abort(403)
    return redirect(url_for('requests'))

@app.route('/products')
def products():
    data=db().table('products').select('*, users(name)').eq('is_active',True).order('created_at',desc=True).execute().data if sb else []
    for x in data: x['maker_name']=(x.get('users') or {}).get('name','')
    return render_template('products.html',title='Handmade shop',items=data)

@app.route('/product/<int:ident>')
def product_detail(ident):
    data=db().table('products').select('*, users(name)').eq('id',ident).limit(1).execute().data if sb else []
    if not data: abort(404)
    x=data[0]; x['maker_name']=(x.get('users') or {}).get('name','')
    return render_template('product_detail.html',title=x['name'],item=x)

@app.route('/product/new',methods=['GET','POST'])
@app.route('/product/<int:ident>/edit',methods=['GET','POST'])
@role_required('maker')
def product_form(ident=None):
    item=one('products',ident) if ident else None
    if ident and (not item or item['maker_id']!=current_user()['id']): abort(404)
    if request.method=='POST':
        d=request.form
        try:
            payload={'name':d['name'].strip(),'category':d['category'],'description':d['description'].strip(),'price':float(d['price']),'stock':int(d['stock']),'is_active':d.get('is_active')=='1' if item else True}
            if payload['price']<0 or payload['stock']<0: raise ValueError('Enter a valid price and stock quantity.')
            image=save_image('image','products')
            if image: payload['image_path']=image
            if item: db().table('products').update(payload).eq('id',ident).execute()
            else: payload['maker_id']=current_user()['id']; db().table('products').insert(payload).execute()
            flash('Product saved.','success'); return redirect(url_for('my_products'))
        except Exception as e: flash(str(e) if isinstance(e,ValueError) else 'Could not save product.','error')
    return render_template('product_form.html',title='Product',item=item)

@app.route('/my-products')
@role_required('maker')
def my_products():
    items=db().table('products').select('*').eq('maker_id',current_user()['id']).order('created_at',desc=True).execute().data
    return render_template('my_products.html',title='My products',items=items)

@app.post('/product/<int:ident>/toggle')
@role_required('maker')
def product_toggle(ident):
    x=one('products',ident)
    if not x or x['maker_id']!=current_user()['id']: abort(404)
    db().table('products').update({'is_active':not x['is_active']}).eq('id',ident).execute(); flash('Product visibility updated.','success'); return redirect(url_for('my_products'))

@app.post('/product/<int:ident>/order')
@role_required('buyer')
def place_order(ident):
    p=one('products',ident); qty=int(request.form.get('quantity',0))
    if not p or not p['is_active'] or qty<1 or qty>p['stock']: flash('This product is not available in that quantity.','error'); return redirect(url_for('product_detail',ident=ident))
    d=request.form; total=qty*float(p['price'])
    db().table('product_orders').insert({'product_id':ident,'buyer_id':current_user()['id'],'quantity':qty,'unit_price':p['price'],'total_price':total,'contact_name':d.get('contact_name',current_user()['name']),'contact_phone':d.get('contact_phone',''),'pickup_address':d.get('pickup_address',current_user()['location']),'buyer_note':d.get('buyer_note',''),'status':'pending'}).execute()
    db().table('products').update({'stock':p['stock']-qty}).eq('id',ident).execute(); flash('Order request placed.','success'); return redirect(url_for('orders'))

@app.route('/orders')
@role_required('buyer','maker')
def orders():
    u=current_user(); purchases=db().table('product_orders').select('*, products(name,maker_id)').eq('buyer_id',u['id']).order('created_at',desc=True).execute().data
    sales=[]
    if u['role']=='maker':
        prods=rows('products',maker_id=u['id']); ids=[p['id'] for p in prods]
        for pid in ids: sales += db().table('product_orders').select('*, products(name)').eq('product_id',pid).order('created_at',desc=True).execute().data
    return render_template('orders.html',title='Orders',purchases=purchases,sales=sales)

@app.post('/order/<int:ident>/<action>')
@login_required
def order_action(ident,action):
    o=one('product_orders',ident); u=current_user()
    if not o: abort(404)
    p=one('products',o['product_id']); status=o['status']; new=None
    if u['role']=='maker' and p['maker_id']==u['id']:
        new={'accept':'accepted','ready':'ready','complete':'completed','decline':'cancelled'}.get(action)
    elif u['role']=='buyer' and o['buyer_id']==u['id'] and status=='pending' and action=='cancel': new='cancelled'
    if not new: abort(403)
    db().table('product_orders').update({'status':new}).eq('id',ident).execute()
    if new in ('cancelled',): db().table('products').update({'stock':p['stock']+o['quantity']}).eq('id',p['id']).execute()
    flash('Order status updated.','success'); return redirect(url_for('orders'))

@app.route('/admin')
@role_required('admin')
def admin(): return render_template('admin.html',title='Admin',users=rows('users'),fabrics=rows('fabric_listings'),products=rows('products'))

@app.errorhandler(500)
def internal_error(e): return render_template('error.html',title='Something went wrong',message='Please check your Supabase connection and table setup.'),500

if __name__ == '__main__': app.run(host='127.0.0.1', port=5000, debug=True)
