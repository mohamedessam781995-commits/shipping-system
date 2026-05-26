import sqlite3
from datetime import datetime
from flask import Flask, render_template_string, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'shipping_pro_elite_2026'
DB_NAME = "shipping_v3.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT, company_code TEXT UNIQUE, company_name TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, company_code TEXT, username TEXT, password TEXT, role TEXT,
            UNIQUE(company_code, username)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS shipments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_code TEXT,
            tracking_number TEXT,
            client_username TEXT,
            receiver_name TEXT,
            receiver_phone TEXT,
            governorate TEXT,
            zone TEXT,
            address TEXT,
            quantity INTEGER,
            shipment_type TEXT,
            payment_method TEXT,
            cod_amount REAL DEFAULT 0,
            prepaid_amount REAL DEFAULT 0,
            shipping_cost REAL DEFAULT 0,
            status TEXT,
            delay_reason TEXT,
            next_delivery_date TEXT,
            payment_status TEXT DEFAULT 'Unpaid',
            courier_name TEXT,
            courier_phone TEXT,
            pickup_courier TEXT,
            pickup_date TEXT,
            created_at TEXT,
            created_by TEXT,
            last_updated TEXT
        )
    ''')
    cursor.execute("INSERT OR IGNORE INTO companies (company_code, company_name) VALUES ('DEMO', 'روكيت شحن جروب')")
    cursor.execute("INSERT OR IGNORE INTO users (company_code, username, password, role) VALUES ('DEMO', 'admin', 'admin123', 'Admin')")
    cursor.execute("INSERT OR IGNORE INTO users (company_code, username, password, role) VALUES ('DEMO', 'disp', 'disp123', 'Dispatcher')")
    cursor.execute("INSERT OR IGNORE INTO users (company_code, username, password, role) VALUES ('DEMO', 'mohamed', 'client123', 'Client')")
    conn.commit()
    conn.close()

init_db()

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        company = request.form['company'].upper().strip()
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT role FROM users WHERE company_code=? AND username=? AND password=?", (company, username, password))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            session['company'] = company
            session['username'] = username
            session['role'] = user[0]
            if user[0] == 'Admin': return redirect(url_for('admin_dashboard'))
            elif user[0] == 'Dispatcher': return redirect(url_for('dispatcher_dashboard'))
            elif user[0] == 'Client': return redirect(url_for('client_dashboard'))
        else:
            return "<script>alert('خطأ في بيانات الدخول!'); window.location='/login';</script>"
            
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <title>تسجيل الدخول | نظام الشحن المطور</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.rtl.min.css" rel="stylesheet">
        <style>
            body { background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); height: 100vh; display: flex; align-items: center; justify-content: center; font-family: 'Segoe UI', system-ui; }
            .login-card { background: rgba(30, 41, 59, 0.75); backdrop-filter: blur(12px); border: 1px solid #475569; border-radius: 24px; box-shadow: 0 25px 50px -12px rgba(0,0,0,0.5); padding: 45px; width: 100%; max-width: 440px; color: white; }
            .form-control { background-color: #0f172a; border: 1px solid #334155; color: white; text-align: center; border-radius: 12px; padding: 12px; }
            .form-control:focus { background-color: #0f172a; color: white; border-color: #3b82f6; box-shadow: 0 0 0 4px rgba(59,130,246,0.25); }
            .btn-primary { background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%); border: none; font-weight: bold; padding: 13px; border-radius: 12px; }
        </style>
    </head>
    <body>
        <div class="login-card text-center">
            <h2 class="mb-1 fw-bold">🚀 نظام لوجستيات الذكي</h2>
            <p class="text-muted small mb-4">إدارة وتتبع الشحنات والحسابات</p>
            <form method="POST">
                <div class="mb-3"><input type="text" name="company" class="form-control" placeholder="كود الشركة" required></div>
                <div class="mb-3"><input type="text" name="username" class="form-control" placeholder="اسم المستخدم" required></div>
                <div class="mb-3"><input type="password" name="password" class="form-control" placeholder="كلمة المرور" required></div>
                <button type="submit" class="btn btn-primary w-100">تسجيل الدخول الآمن 🔐</button>
            </form>
        </div>
    </body>
    </html>
    ''')

def render_pro_layout(title, menu_html, content_html):
    return render_template_string(f'''
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{title}</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.rtl.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <style>
            body {{ background-color: #f8fafc; font-family: 'Segoe UI', sans-serif; color: #1e293b; }}
            .wrapper {{ display: flex; width: 100%; }}
            .sidebar-right {{ background: #0f172a; min-width: 260px; max-width: 260px; min-height: 100vh; color: #94a3b8; }}
            .sidebar-right .sidebar-header {{ padding: 25px 20px; background: #020617; text-align: center; border-bottom: 1px solid #1e293b; }}
            .sidebar-right a {{ color: #94a3b8; text-decoration: none; padding: 15px 20px; display: block; font-size: 14px; border-bottom: 1px solid #1e293b; transition: 0.2s; }}
            .sidebar-right a:hover, .sidebar-right a.active {{ color: white; background: #2563eb; font-weight: bold; }}
            .main-panel {{ width: 100%; padding: 25px; min-height: 100vh; }}
            .top-navbar {{ background: white; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); padding: 15px 25px; margin-bottom: 25px; display: flex; justify-content: space-between; align-items: center; border: 1px solid #e2e8f0; }}
            .card-custom {{ background: white; border-radius: 12px; border: 1px solid #e2e8f0; box-shadow: 0 2px 4px rgba(0,0,0,0.02); padding: 25px; margin-bottom: 25px; }}
            
            /* التنسيق المتطابق تماماً مع الصورة المرفقة */
            .table-responsive {{ border-radius: 10px; border: 1px solid #e2e8f0; background: white; }}
            .table {{ margin-bottom: 0; width: 100%; vertical-align: middle; }}
            .table th {{ background: #f8fafc !important; font-weight: 700; color: #475569; padding: 14px 10px; font-size: 13.5px; border-bottom: 2px solid #cbd5e1; text-align: center; }}
            .table td {{ padding: 14px 10px; font-size: 13.5px; color: #334155; border-bottom: 1px solid #f1f5f9; text-align: center; }}
            .table tbody tr:hover {{ background-color: #f8fafc; }}
            
            /* تصميم الـ Badges والحالات طبقاً للصورة */
            .status-tag {{ padding: 5px 12px; border-radius: 6px; font-size: 12px; font-weight: 600; display: inline-block; }}
            .st-pending {{ background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; }} /* قيد المراجعة - رمادي */
            .st-approved {{ background: #e0f2fe; color: #0369a1; }}
            .st-pickupassigned {{ background: #f3e8ff; color: #6b21a8; }}
            .st-inwarehouse {{ background: #f1f5f9; color: #1e293b; }}
            .st-delivering {{ background: #e0e7ff; color: #3730a3; }}
            .st-delivered {{ background: #dcfce7; color: #15803d; border: 1px solid #bbf7d0; }} /* تم التسليم - أخضر */
            .st-delayed {{ background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }}   /* مؤجل - برتقالي */
            .st-failed {{ background: #fee2e2; color: #b91c1c; border: 1px solid #fca5a5; }}    /* فشل - أحمر */
        </style>
    </head>
    <body>
        <div class="wrapper">
            <div class="sidebar-right">
                <div class="sidebar-header">
                    <h4 class="text-white mb-2 fw-bold">📦 سيستم الشحن</h4>
                    <span class="badge bg-primary px-3">{session.get('username')}</span>
                </div>
                {menu_html}
            </div>
            <div class="main-panel">
                <div class="top-navbar">
                    <h5 class="mb-0 fw-bold">{title}</h5>
                    <a href="/logout" class="btn btn-sm btn-outline-danger px-3">خروج آمن</a>
                </div>
                {content_html}
            </div>
        </div>
    </body>
    </html>
    ''')

# ==================== 1. لوحة المديـر العام ADMIN ====================
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'username' not in session or session['role'] != 'Admin': return redirect('/login')
    
    f_merchant = request.args.get('f_merchant', '')
    f_status = request.args.get('f_status', '')
    f_payment = request.args.get('f_payment', '')
    f_start = request.args.get('f_start', '')
    f_end = request.args.get('f_end', '')
    f_courier_name = request.args.get('f_courier_name', '')
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    base_q = "SELECT * FROM shipments WHERE company_code=?"
    params = [session['company']]
    
    if f_merchant: base_q += " AND client_username LIKE ?"; params.append(f"%{f_merchant}%")
    if f_status: base_q += " AND status = ?"; params.append(f_status)
    if f_payment: base_q += " AND payment_status = ?"; params.append(f_payment)
    if f_courier_name: base_q += " AND courier_name LIKE ?"; params.append(f"%{f_courier_name}%")
    if f_start: base_q += " AND created_at >= ?"; params.append(f_start + " 00:00")
    if f_end: base_q += " AND created_at <= ?"; params.append(f_end + " 23:59")
    
    base_q += " ORDER BY id DESC"
    cursor.execute(base_q, params)
    shipments_list = cursor.fetchall()
    
    cursor.execute('''
        SELECT courier_name, COUNT(*), 
               SUM(CASE WHEN status='Delivered' THEN 1 ELSE 0 END),
               SUM(CASE WHEN status='Delayed' THEN 1 ELSE 0 END),
               SUM(CASE WHEN status='Failed' THEN 1 ELSE 0 END)
        FROM shipments 
        WHERE company_code=? AND courier_name IS NOT NULL AND courier_name != ''
        GROUP BY courier_name
    ''', (session['company'],))
    courier_performance = cursor.fetchall()
    conn.close()
    
    menu = '''
    <a class="active" href="/admin/dashboard"><i class="fa-solid fa-chart-pie me-2"></i> الداشبورد والفلاتر</a>
    <a href="/admin/pending"><i class="fa-solid fa-clock-history me-2"></i> الشحنات المنتظرة</a>
    <a href="/admin/users"><i class="fa-solid fa-users-gear me-2"></i> الحسابات والتجار</a>
    <a href="/admin/finance"><i class="fa-solid fa-wallet me-2"></i> تقفيل الحسابات</a>
    '''
    
    status_map = {
        'Pending': 'قيد المراجعة', 'Approved': 'موافق عليه للبيك اب', 'Pickup Assigned': 'تخصيص بيك اب',
        'In Warehouse': 'في المخزن', 'Delivering': 'خرج للتوصيل 🛵', 'Delivered': 'تم التسليم والتحصيل ✅',
        'Delayed': 'مؤجل ⏳', 'Failed': 'فشل التسليم / مرتجع ❌'
    }

    content = f'''
    <div class="card-custom">
        <h6 class="fw-bold text-primary mb-3"><i class="fa-solid fa-filter me-2"></i> البحث والفرز المتقدم المطور</h6>
        <form method="GET" class="row g-3">
            <div class="col-md-3"><label class="small mb-1 fw-bold">اسم التاجر</label><input type="text" name="f_merchant" value="{f_merchant}" class="form-control" placeholder="كل التجار..."></div>
            <div class="col-md-2"><label class="small mb-1 fw-bold">الحالة</label><select name="f_status" class="form-select"><option value="">كل الحالات</option><option value="Pending" {"selected" if f_status=="Pending" else ""}>قيد المراجعة</option><option value="Delivered" {"selected" if f_status=="Delivered" else ""}>تم التسليم</option><option value="Delayed" {"selected" if f_status=="Delayed" else ""}>مؤجل</option><option value="Failed" {"selected" if f_status=="Failed" else ""}>فاشل / مرتجع</option></select></div>
            <div class="col-md-2"><label class="small mb-1 fw-bold">الموقف المالي</label><select name="f_payment" class="form-select"><option value="">كل الحالات المادية</option><option value="Unpaid" {"selected" if f_payment=="Unpaid" else ""}>قيد التحصيل</option><option value="Paid" {"selected" if f_payment=="Paid" else ""}>تمت التسوّية (مغلق)</option></select></div>
            <div class="col-md-2"><label class="small mb-1 fw-bold">من تاريخ</label><input type="date" name="f_start" value="{f_start}" class="form-control"></div>
            <div class="col-md-2"><label class="small mb-1 fw-bold">إلى تاريخ</label><input type="date" name="f_end" value="{f_end}" class="form-control"></div>
            <div class="col-md-1 d-flex align-items-end"><button type="submit" class="btn btn-primary w-100 fw-bold">تطبيق</button></div>
        </form>
    </div>

    <div class="card-custom">
        <h6 class="fw-bold text-dark mb-3"><i class="fa-solid fa-list-check text-success me-2"></i> كشف البيانات الرئيسي المنسق</h6>
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>البوليصة</th>
                        <th>التاجر</th>
                        <th>المستلم وهاتفه</th>
                        <th>المحافظة والمنطقة</th>
                        <th>طريقة الدفع</th>
                        <th>مبلغ الـ COD</th>
                        <th>الحالة بالسيستم</th>
                        <th>الحسابات</th>
                    </tr>
                </thead>
                <tbody>
    '''
    for s in shipments_list:
        clean_cls = s[15].lower().replace(" ", "")
        pay_status_text = '<span class="badge bg-success">تمت التسوية ✅</span>' if s[18] == 'Paid' else '<span class="badge bg-warning text-dark">قيد التحصيل ⏳</span>'
        
        pm = s[11] or ""
        cod_show = f"{s[12]} ج"
        if "بالكامل" in pm:
            cod_show = "<span class='text-primary fw-bold'>0 ج (شحن فقط)</span>"
            
        content += f'''
            <tr>
                <td><b>{s[2] or "معلق"}</b></td>
                <td><span class="badge bg-secondary">{s[3]}</span></td>
                <td>{s[4]}<br><small class="text-muted">{s[5]}</small></td>
                <td>{s[6]} - {s[7]}</td>
                <td><small class="fw-bold text-dark">{pm}</small></td>
                <td>{cod_show}</td>
                <td><span class="status-tag st-{clean_cls}">{status_map.get(s[15], s[15])}</span></td>
                <td>{pay_status_text}</td>
            </tr>
        '''
    if not shipments_list:
        content += '<tr><td colspan="8" class="text-center py-4 text-muted">لا توجد نتائج بحث مطابقة.</td></tr>'
        
    content += f'''
                </tbody>
            </table>
        </div>
    </div>

    <div class="card-custom">
        <h6 class="fw-bold text-dark mb-3"><i class="fa-solid fa-star-half-stroke text-warning me-2"></i> كفاءة وفاعلية مناديب التوصيل</h6>
        <div class="table-responsive">
            <table class="table table-bordered">
                <thead class="table-dark">
                    <tr>
                        <th>اسم المندوب</th>
                        <th>إجمالي العهدة</th>
                        <th>تم تسليمه</th>
                        <th>مؤجل</th>
                        <th>فشل / مرتجع</th>
                        <th>نسبة النجاح الفعلي</th>
                    </tr>
                </thead>
                <tbody>
    '''
    for cp in courier_performance:
        success_rate = round((cp[2] / cp[1]) * 100, 1) if cp[1] > 0 else 0
        content += f'''
            <tr>
                <td><b>{cp[0]}</b></td>
                <td><span class="badge bg-dark px-3">{cp[1]} طرد</span></td>
                <td class="text-success fw-bold">{cp[2]}</td>
                <td class="text-warning fw-bold">{cp[3]}</td>
                <td class="text-danger fw-bold">{cp[4]}</td>
                <td>
                    <div class="progress" style="height: 18px; border-radius:6px;">
                        <div class="progress-bar bg-success" role="progressbar" style="width: {success_rate}%">{success_rate}%</div>
                    </div>
                </td>
            </tr>
        '''
    content += '</tbody></table></div></div>'
    return render_pro_layout("لوحة الإدارة والمتابعة الشاملة", menu, content)

@app.route('/admin/pending')
def admin_pending():
    if 'username' not in session or session['role'] != 'Admin': return redirect('/login')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM shipments WHERE company_code=? AND status='Pending' ORDER BY id DESC", (session['company'],))
    pending_list = cursor.fetchall()
    conn.close()
    
    menu = '''
    <a href="/admin/dashboard"><i class="fa-solid fa-chart-pie me-2"></i> الداشبورد والفلاتر</a>
    <a class="active" href="/admin/pending"><i class="fa-solid fa-clock-history me-2"></i> الشحنات المنتظرة</a>
    <a href="/admin/users"><i class="fa-solid fa-users-gear me-2"></i> الحسابات والتجار</a>
    <a href="/admin/finance"><i class="fa-solid fa-wallet me-2"></i> تقفيل الحسابات</a>
    '''
    content = '''
    <div class="card-custom">
        <h5 class="fw-bold mb-3">⏳ طرود جديدة واردة في انتظار الموافقة وتوليد البوليصة</h5>
        <div class="table-responsive">
            <table class="table">
                <thead>
                    <tr>
                        <th>التاجر</th>
                        <th>المستلم</th>
                        <th>العنوان والموقع</th>
                        <th>طريقة الدفع</th>
                        <th>المبلغ المطلوب</th>
                        <th>إجراء</th>
                    </tr>
                </thead>
                <tbody>
    '''
    for r in pending_list:
        content += f'''
        <tr>
            <td><b>{r[3]}</b></td>
            <td>{r[4]}<br><small class="text-muted">{r[5]}</small></td>
            <td>{r[6]} - {r[7]}</td>
            <td><span class="badge bg-info text-dark">{r[11]}</span></td>
            <td class="text-success fw-bold">{r[12]} ج</td>
            <td>
                <a href="/admin/verify/{r[0]}/approve" class="btn btn-sm btn-success px-3 fw-bold">قبول وإصدار البوليصة ✅</a>
                <a href="/admin/verify/{r[0]}/reject" class="btn btn-sm btn-outline-danger px-2">رفض</a>
            </td>
        </tr>
        '''
    if not pending_list: content += '<tr><td colspan="6" class="text-center text-muted py-4">لا توجد طلبات معلقة حالياً.</td></tr>'
    content += '</tbody></table></div></div>'
    return render_pro_layout("مراجعة وقبول الشحنات", menu, content)

@app.route('/admin/verify/<int:id>/<string:act>')
def admin_verify(id, act):
    if 'username' not in session or session['role'] != 'Admin': return redirect('/login')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    if act == "approve":
        tracking_num = f"TRK-{id:06d}"
        cursor.execute("UPDATE shipments SET status='Approved', tracking_number=?, last_updated=? WHERE id=?", (tracking_num, datetime.now().strftime("%Y-%m-%d %H:%M"), id))
    else:
        cursor.execute("UPDATE shipments SET status='Failed', delay_reason='مرفوض من الإدارة', last_updated=? WHERE id=?", (datetime.now().strftime("%Y-%m-%d %H:%M"), id))
    conn.commit()
    conn.close()
    return redirect('/admin/pending')

@app.route('/admin/users', methods=['GET', 'POST'])
def admin_users():
    if 'username' not in session or session['role'] != 'Admin': return redirect('/login')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    if request.method == 'POST':
        u = request.form['u'].strip(); p = request.form['p'].strip(); r = request.form['r']
        cursor.execute("INSERT OR REPLACE INTO users (company_code, username, password, role) VALUES (?, ?, ?, ?)", (session['company'], u, p, r))
        conn.commit()
    cursor.execute("SELECT id, username, password, role FROM users WHERE company_code=?", (session['company'],))
    users_list = cursor.fetchall()
    conn.close()
    
    menu = '''
    <a href="/admin/dashboard"><i class="fa-solid fa-chart-pie me-2"></i> الداشبورد والفلاتر</a>
    <a href="/admin/pending"><i class="fa-solid fa-clock-history me-2"></i> الشحنات المنتظرة</a>
    <a class="active" href="/admin/users"><i class="fa-solid fa-users-gear me-2"></i> الحسابات والتجار</a>
    <a href="/admin/finance"><i class="fa-solid fa-wallet me-2"></i> تقفيل الحسابات</a>
    '''
    content = f'''
    <div class="row">
        <div class="col-md-4"><div class="card-custom"><h5>➕ إضافة حساب</h5><hr><form method="POST"><div class="mb-3"><label class="small mb-1">اسم المستخدم</label><input type="text" name="u" class="form-control" required></div><div class="mb-3"><label class="small mb-1">كلمة المرور</label><input type="text" name="p" class="form-control" required></div><div class="mb-4"><label class="small mb-1">الصلاحية</label><select name="r" class="form-select"><option>Client</option><option>Dispatcher</option><option>Admin</option></select></div><button type="submit" class="btn btn-primary w-100">حفظ وتأكيد</button></form></div></div>
        <div class="col-md-8"><div class="card-custom"><h5>👥 الحسابات المسجلة</h5><div class="table-responsive"><table class="table"><thead><tr><th>الحساب</th><th>الباسورد</th><th>الصلاحية</th><th>إجراء</th></tr></thead><tbody>
    '''
    for usr in users_list:
        content += f'<tr><td><b>{usr[1]}</b></td><td>{usr[2]}</td><td><span class="badge bg-dark">{usr[3]}</span></td><td><a href="/admin/users/del/{usr[0]}" class="btn btn-sm btn-outline-danger">حذف</a></td></tr>'
    content += '</tbody></table></div></div></div></div>'
    return render_pro_layout("إدارة الحسابات", menu, content)

@app.route('/admin/users/del/<int:id>')
def admin_del_user(id):
    if 'username' not in session or session['role'] != 'Admin': return redirect('/login')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id=? AND company_code=?", (id, session['company']))
    conn.commit()
    conn.close()
    return redirect('/admin/users')

@app.route('/admin/finance')
def admin_finance():
    if 'username' not in session or session['role'] != 'Admin': return redirect('/login')
    f_search = request.args.get('f_search', '').strip()
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    q = "SELECT id, tracking_number, client_username, receiver_name, cod_amount, shipping_cost, payment_method FROM shipments WHERE company_code=? AND status='Delivered' AND payment_status='Unpaid'"
    p = [session['company']]
    if f_search: q += " AND client_username LIKE ?"; p.append(f"%{f_search}%")
    cursor.execute(q, p)
    unpaid_shipments = cursor.fetchall()
    conn.close()
    
    menu = '''
    <a href="/admin/dashboard"><i class="fa-solid fa-chart-pie me-2"></i> الداشبورد والفلاتر</a>
    <a href="/admin/pending"><i class="fa-solid fa-clock-history me-2"></i> الشحنات المنتظرة</a>
    <a href="/admin/users"><i class="fa-solid fa-users-gear me-2"></i> الحسابات والتجار</a>
    <a class="active" href="/admin/finance"><i class="fa-solid fa-wallet me-2"></i> تقفيل الحسابات</a>
    '''
    
    content = f'''
    <div class="card-custom">
        <h6 class="fw-bold mb-2">💵 بحث وتصفية حسابات تاجر معين لإجراء تسوية ميزانية</h6>
        <form method="GET" class="row g-2">
            <div class="col-md-9"><input type="text" name="f_search" value="{f_search}" class="form-control" placeholder="اكتب كود أو اسم التاجر..."></div>
            <div class="col-md-3"><button type="submit" class="btn btn-dark w-100">عرض الحسابات جاري التحصيل</button></div>
        </form>
    </div>

    <div class="card-custom">
        <h5 class="fw-bold text-danger mb-3">💵 طرود تم تسليمها قيد التسوّية والتحصيل الحسابي</h5>
        <div class="table-responsive">
            <table class="table table-hover">
                <thead class="table-light">
                    <tr>
                        <th>البوليصة</th>
                        <th>التاجر</th>
                        <th>المستلم</th>
                        <th>طريقة الدفع</th>
                        <th>مبلغ الـ COD</th>
                        <th>أجر شحن الشركة</th>
                        <th>الصافي المستحق للتاجر</th>
                        <th>إجراء تسوية</th>
                    </tr>
                </thead>
                <tbody>
    '''
    for s in unpaid_shipments:
        is_prepaid_full = "بالكامل" in (s[6] or "")
        if is_prepaid_full:
            net_calc = 0 - s[5]
            cod_display = "0 ج (مدفوع مسبقاً)"
            net_display = f"<span class='text-danger fw-bold'>{net_calc} ج (خصم شحن)</span>"
        else:
            net_calc = s[4] - s[5]
            cod_display = f"{s[4]} ج"
            net_display = f"<span class='text-success fw-bold'>{net_calc} ج</span>"
            
        content += f'''
        <tr>
            <td><b>{s[1]}</b></td>
            <td><span class="badge bg-secondary">{s[2]}</span></td>
            <td>{s[3]}</td>
            <td><small>{s[6]}</small></td>
            <td>{cod_display}</td>
            <td class="text-danger">-{s[5]} ج</td>
            <td>{net_display}</td>
            <td><a href="/admin/finance/pay/{s[0]}" class="btn btn-sm btn-success fw-bold px-3">تأكيد تحويل الكاش وإغلاق الحساب 💵</a></td>
        </tr>
        '''
    if not unpaid_shipments: content += '<tr><td colspan="8" class="text-center text-muted py-4">لا توجد حسابات معلقة بانتظار تسويات.</td></tr>'
    content += '</tbody></table></div></div>'
    return render_pro_layout("مركز التسوّيات المالية", menu, content)

@app.route('/admin/finance/pay/<int:id>')
def admin_pay_shipment(id):
    if 'username' not in session or session['role'] != 'Admin': return redirect('/login')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE shipments SET payment_status='Paid', last_updated=? WHERE id=? AND company_code=?", (datetime.now().strftime("%Y-%m-%d %H:%M"), id, session['company']))
    conn.commit()
    conn.close()
    return redirect('/admin/finance')


# ==================== 2. لوحة حركة التوزيع DISPATCHER ====================
@app.route('/dispatcher/dashboard', methods=['GET', 'POST'])
def dispatcher_dashboard():
    if 'username' not in session or session['role'] != 'Dispatcher': return redirect('/login')
    f_courier = request.args.get('f_courier', '')
    f_track = request.args.get('f_track', '')
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if request.method == 'POST':
        s_id = request.form['s_id']
        action_step = request.form['action_step']
        
        if action_step == "assign_pickup":
            p_courier = request.form['p_courier'].strip()
            p_date = request.form['p_date'].strip()
            cursor.execute("UPDATE shipments SET pickup_courier=?, pickup_date=?, status='Pickup Assigned', last_updated=? WHERE id=?", (p_courier, p_date, datetime.now().strftime("%Y-%m-%d %H:%M"), s_id))
        elif action_step == "receive_warehouse":
            cursor.execute("UPDATE shipments SET status='In Warehouse', last_updated=? WHERE id=?", (datetime.now().strftime("%Y-%m-%d %H:%M"), s_id))
        elif action_step == "assign_delivery":
            c_name = request.form['c_name'].strip()
            c_phone = request.form['c_phone'].strip()
            cursor.execute("UPDATE shipments SET courier_name=?, courier_phone=?, status='Delivering', last_updated=? WHERE id=?", (c_name, c_phone, datetime.now().strftime("%Y-%m-%d %H:%M"), s_id))
        elif action_step == "final_status":
            f_status = request.form['f_status']
            reason = request.form.get('reason', '')
            next_date = request.form.get('next_date', '')
            cursor.execute("UPDATE shipments SET status=?, delay_reason=?, next_delivery_date=?, last_updated=? WHERE id=?", (f_status, reason, next_date, datetime.now().strftime("%Y-%m-%d %H:%M"), s_id))
        conn.commit()

    q = "SELECT * FROM shipments WHERE company_code=? AND status != 'Pending'"
    p = [session['company']]
    if f_courier: q += " AND courier_name LIKE ?"; p.append(f"%{f_courier}%")
    if f_track: q += " AND tracking_number LIKE ?"; p.append(f"%{f_track}%")
    q += " ORDER BY id DESC"
    
    cursor.execute(q, p)
    records = cursor.fetchall()
    conn.close()
    
    menu = '''
    <a class="active" href="/dispatcher/dashboard"><i class="fa-solid fa-truck-ramp-box me-2"></i> التشغيل اللوجستي وحركة المناديب</a>
    <a href="/dispatcher/manifest"><i class="fa-solid fa-print me-2"></i> طباعة كشوفات المانيفست 🖨️</a>
    '''
    
    content = f'''
    <div class="card-custom">
        <h5 class="fw-bold mb-3">🔍 تتبع مسارات الخطوط الميدانية وتوجيه الحركة</h5>
        <form method="GET" class="row g-3">
            <div class="col-md-4"><input type="text" name="f_track" value="{f_track}" class="form-control" placeholder="بحث برقم البوليصة"></div>
            <div class="col-md-4"><input type="text" name="f_courier" value="{f_courier}" class="form-control" placeholder="اسم المندوب لعرض الطرود معه..."></div>
            <div class="col-md-4"><button type="submit" class="btn btn-primary w-100 fw-bold">تطبيق الفحص والمطابقة</button></div>
        </form>
    </div>

    <div class="card-custom">
        <div class="table-responsive">
            <table class="table">
                <thead>
                    <tr>
                        <th>رقم البوليصة</th>
                        <th>التاجر العميل</th>
                        <th>المستلم وعنوانه التفصيلي</th>
                        <th>الموقع زون</th>
                        <th>الحالة الجارية</th>
                        <th>التحديث والتحويل</th>
                    </tr>
                </thead>
                <tbody>
    '''
    for s in records:
        badge_cls = s[15].lower().replace(" ", "")
        content += f'''
        <tr>
            <td><b class="text-primary">{s[2]}</b><br><small class="text-muted">COD: {s[12]} ج</small></td>
            <td><b>{s[3]}</b></td>
            <td><b>{s[4]}</b><br><small class="text-muted">{s[8]} (ت: {s[5]})</small></td>
            <td>{s[6]} - {s[7]}</td>
            <td>
                <span class="status-tag st-{badge_cls}">{s[15]}</span>
                {f'<br><small class="text-warning fw-bold">تأجيل لـ: {s[17]}</small>' if s[17] else ''}
                {f'<br><small class="text-danger">السبب: {s[16]}</small>' if s[16] else ''}
            </td>
            <td style="min-width:300px;">
        '''
        if s[15] == "Approved":
            content += f'''
            <form method="POST" class="row g-2">
                <input type="hidden" name="s_id" value="{s[0]}"><input type="hidden" name="action_step" value="assign_pickup">
                <div class="col-6"><input type="text" name="p_courier" class="form-control form-control-sm" placeholder="اسم مندوب البيك اب" required></div>
                <div class="col-6"><input type="text" name="p_date" class="form-control form-control-sm" placeholder="تاريخ الجمع" required></div>
                <div class="col-12"><button type="submit" class="btn btn-warning btn-sm w-100 fw-bold">إسناد أمر البيك اب ⏳</button></div>
            </form>
            '''
        elif s[15] == "Pickup Assigned":
            content += f'''
            <div class="p-1 bg-light text-center small mb-1">خارج للجمع مع: {s[19]}</div>
            <form method="POST"><input type="hidden" name="s_id" value="{s[0]}"><input type="hidden" name="action_step" value="receive_warehouse"><button type="submit" class="btn btn-secondary btn-sm w-100">تم الاستلام في مخزن الشركة 🏢</button></form>
            '''
        elif s[15] == "In Warehouse" or s[15] == "Delayed":
            content += f'''
            <form method="POST" class="row g-2">
                <input type="hidden" name="s_id" value="{s[0]}"><input type="hidden" name="action_step" value="assign_delivery">
                <div class="col-6"><input type="text" name="c_name" class="form-control form-control-sm" placeholder="المندوب المستلم للتوصيل" required></div>
                <div class="col-6"><input type="text" name="c_phone" class="form-control form-control-sm" placeholder="رقم المندوب" required></div>
                <div class="col-12"><button type="submit" class="btn btn-primary btn-sm w-100 fw-bold">تأكيد خروج المحاولة مع المندوب 🛵</button></div>
            </form>
            '''
        elif s[15] == "Delivering":
            content += f'''
            <div class="p-1 bg-light text-center small mb-2 fw-bold">مع كابتن: {s[19]}</div>
            <form method="POST" class="row g-2">
                <input type="hidden" name="s_id" value="{s[0]}"><input type="hidden" name="action_step" value="final_status">
                <div class="col-12">
                    <select name="f_status" class="form-select form-select-sm" onchange="var d=document.getElementById('delayed_div_{s[0]}'); if(this.value==='Delayed') d.style.display='block'; else d.style.display='none';">
                        <option value="Delivered">✅ تم التسليم والتحصيل</option>
                        <option value="Delayed">⏳ تأجيل الطرد لوقت آخر</option>
                        <option value="Failed">❌ فشل وارتجاع كلي للمقر</option>
                    </select>
                </div>
                <div class="col-12" id="delayed_div_{s[0]}" style="display:none;">
                    <input type="text" name="reason" class="form-control form-control-sm mb-1" placeholder="سبب التأجيل">
                    <input type="date" name="next_date" class="form-control form-control-sm">
                </div>
                <div class="col-12"><button type="submit" class="btn btn-success btn-sm w-100">تحديث وإغلاق</button></div>
            </form>
            '''
        else:
            p_badge = "✅ حساب مسوى ومغلق" if s[18] == 'Paid' else "⏳ بانتظار إرسال الأموال للتاجر"
            content += f'<div class="text-center py-1 small text-muted font-weight-bold">{p_badge}</div>'
            
        content += '</td></tr>'
    content += '</tbody></table></div></div>'
    return render_pro_layout("لوحة تسيير حركة التوزيع واللوجستيات", menu, content)

@app.route('/dispatcher/manifest')
def dispatcher_manifest():
    if 'username' not in session or session['role'] != 'Dispatcher': return redirect('/login')
    f_courier = request.args.get('f_courier', '').strip()
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    query = "SELECT * FROM shipments WHERE company_code=? AND status='Delivering'"
    params = [session['company']]
    
    if f_courier:
        query += " AND courier_name LIKE ?"
        params.append(f"%{f_courier}%")
        
    cursor.execute(query, params)
    data = cursor.fetchall()
    conn.close()
    
    menu = '''
    <a href="/dispatcher/dashboard"><i class="fa-solid fa-truck-ramp-box me-2"></i> التشغيل اللوجستي وحركة المناديب</a>
    <a class="active" href="/dispatcher/manifest"><i class="fa-solid fa-print me-2"></i> طباعة كشوفات المانيفست 🖨️</a>
    '''
    content = f'''
    <div class="card-custom d-print-none">
        <h5>🖨️ طباعة مانيفست العهدة والمندوب</h5>
        <form method="GET" class="row g-2">
            <div class="col-md-7"><input type="text" name="f_courier" value="{f_courier}" class="form-control" placeholder="اكتب اسم المندوب لعرض كشف طروده التفصيلي..."></div>
            <div class="col-md-3"><button type="submit" class="btn btn-primary w-100">تصفية العهدة</button></div>
            <div class="col-md-2"><button type="button" class="btn btn-success w-100" onclick="window.print()">طباعة 🖨️</button></div>
        </form>
    </div>
    <div class="card-custom">
        <h4 class="text-center mb-1 fw-bold">📋 كشف مانيفست خط السير الرسمي وتوقيعات المستلمين</h4>
        <p class="text-center text-muted small mb-4">الكابتن: {f_courier if f_courier else 'جميع مناديب التوصيل الجاري عملهم'}</p>
        <table class="table table-bordered">
            <thead>
                <tr>
                    <th>البوليصة</th>
                    <th>العميل المستلم</th>
                    <th>رقم الهاتف</th>
                    <th>العنوان والمنطقة</th>
                    <th>المبلغ المحصل (COD)</th>
                    <th>إمضاء المستلم</th>
                </tr>
            </thead>
            <tbody>
    '''
    for r in data:
        pm = r[11] or ""
        cod_show = "0 ج (مدفوع مسبقاً)" if "بالكامل" in pm else f"{r[12]} ج"
        content += f'<tr><td><b>{r[2]}</b></td><td>{r[4]}</td><td>{r[5]}</td><td>{r[6]} - {r[7]} ({r[8]})</td><td class="text-success fw-bold">{cod_show}</td><td style="width:140px;"></td></tr>'
    if not data:
        content += '<tr><td colspan="6" class="text-center py-4 text-muted">لا يوجد طرود في مرحلة التوصيل الفعلي مع هذا المندوب حالياً.</td></tr>'
    content += '</tbody></table></div>'
    return render_pro_layout("طباعة وتجهيز المانيفست", menu, content)


# ==================== 3. لوحة التاجر والكلاينت CLIENT ====================
@app.route('/client/dashboard')
def client_dashboard():
    if 'username' not in session or session['role'] != 'Client': return redirect('/login')
    f_track = request.args.get('f_track', '')
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    q = "SELECT * FROM shipments WHERE company_code=? AND client_username=?"
    p = [session['company'], session['username']]
    if f_track: q += " AND tracking_number LIKE ?"; p.append(f"%{f_track}%")
    q += " ORDER BY id DESC"
    cursor.execute(q, p)
    my_list = cursor.fetchall()
    
    cursor.execute('''
        SELECT 
            SUM(CASE WHEN status='Delivered' AND payment_status='Unpaid' AND payment_method NOT LIKE '%بالكامل%' THEN cod_amount ELSE 0 END),
            SUM(CASE WHEN status='Delivered' AND payment_status='Unpaid' THEN shipping_cost ELSE 0 END)
        FROM shipments WHERE company_code=? AND client_username=?
    ''', (session['company'], session['username']))
    fin = cursor.fetchone()
    conn.close()
    
    collected_cash = fin[0] or 0
    shipping_cost_deducted = fin[1] or 0
    net_wallet = collected_cash - shipping_cost_deducted
    
    menu = '''
    <a class="active" href="/client/dashboard"><i class="fa-solid fa-table-columns me-2"></i> داشبورد شحناتي ومحفظتي</a>
    <a href="/client/add"><i class="fa-solid fa-circle-plus me-2"></i> إنشاء طلب طرد جديد ➕</a>
    <a href="/client/reports"><i class="fa-solid fa-file-invoice-dollar me-2"></i> كشوفات الحساب</a>
    '''
    
    status_map = {
        'Pending': 'قيد المراجعة', 'Approved': 'موافق عليه للبيك اب', 'Pickup Assigned': 'تخصيص بيك اب',
        'In Warehouse': 'في المخزن', 'Delivering': 'خرج للتوصيل 🛵', 'Delivered': 'تم التسليم والتحصيل ✅',
        'Delayed': 'مؤجل ⏳', 'Failed': 'فشل التسليم / مرتجع ❌'
    }
    
    content = f'''
    <div class="card-custom">
        <form method="GET" class="row g-2">
            <div class="col-md-10"><input type="text" name="f_track" value="{f_track}" class="form-control" placeholder="تتبع سريع برقم البوليصة..."></div>
            <div class="col-md-2"><button type="submit" class="btn btn-primary w-100 fw-bold">تتبع</button></div>
        </form>
    </div>

    <div class="row">
        <div class="col-md-4">
            <div class="card-custom bg-dark text-white shadow">
                <h6 class="text-info fw-bold mb-3"><i class="fa-solid fa-wallet me-2"></i> المحفظة الحالية جاري التحصيل</h6>
                <hr style="background-color:#475569;">
                <div class="d-flex justify-content-between mb-2 small"><span>كاش الطرود المسلمة:</span><b>{collected_cash} ج</b></div>
                <div class="d-flex justify-content-between mb-2 small text-warning"><span>مصاريف شحن مخصومة:</span><b>-{shipping_cost_deducted} ج</b></div>
                <hr style="background-color:#475569;">
                <div class="d-flex justify-content-between fs-5 text-success fw-bold"><span>صافي مستحقاتك الجاهزة:</span><span>{net_wallet} ج</span></div>
            </div>
        </div>

        <div class="col-md-8">
            <div class="card-custom">
                <h5 class="fw-bold mb-3">📦 طرودك المسجلة وحالاتها المحدثة</h5>
                <div class="table-responsive">
                    <table class="table table-hover">
                        <thead>
                            <tr>
                                <th>البوليصة</th>
                                <th>اسم المستلم</th>
                                <th>طبيعة السداد</th>
                                <th>الموقف اللوجستي</th>
                                <th>موقف مستحقاتك</th>
                            </tr>
                        </thead>
                        <tbody>
    '''
    for s in my_list:
        badge = s[15] # الحالة الأصلية عشان الـ CSS class
        clean_cls = s[15].lower().replace(" ", "")
        
        # ربط التسوّية المزامنة دقة 100% وحل مشكلة قيد المراجعة للتاجر بعد السداد
        if s[18] == 'Paid':
            p_badge = '<span class="badge bg-success p-2" style="border-radius:6px;">تم تحويل مستحقاتك لحسابك 💵</span>'
        else:
            # هنا التعديل الجوهري: لو مش Paid يقرأ قيد المراجعة زي الـ Badge الرمادي المحبب في الصورة
            p_badge = '<span class="status-tag st-pending">قيد المراجعة ⏳</span>'
        
        extra_txt = ""
        if s[15] == 'Delayed':
            extra_txt = f'<br><small class="text-warning fw-bold">موعد المحاولة التالي: {s[17]}</small>'
        elif s[15] == 'Failed':
            extra_txt = f'<br><small class="text-danger fw-bold">السبب: {s[16]}</small>'
            
        content += f'''
        <tr>
            <td><b>{s[2] or "قيد المراجعة"}</b></td>
            <td>{s[4]}<br><small class="text-muted">{s[5]}</small></td>
            <td><small class="fw-bold">{s[11]}</small></td>
            <td><span class="status-tag st-{clean_cls}">{status_map.get(badge, badge)}</span>{extra_txt}</td>
            <td>{p_badge}</td>
        </tr>
        '''
    if not my_list: content += '<tr><td colspan="5" class="text-center py-4 text-muted">لا يوجد شحنات مسجلة حالياً.</td></tr>'
    content += '</tbody></table></div></div></div></div>'
    return render_pro_layout("لوحة تحكم شحنات التاجر", menu, content)

@app.route('/client/add', methods=['GET', 'POST'])
def client_add():
    if 'username' not in session or session['role'] != 'Client': return redirect('/login')
    if request.method == 'POST':
        r_name = request.form['r_name'].strip(); r_phone = request.form['r_phone'].strip()
        gov = request.form['gov']; zone = request.form['zone']
        
        if zone == "أخرى" or zone == "أخرى / منطقة فرعية":
            zone = request.form.get('custom_zone', 'منطقة فرعية فريدة').strip()
            
        address = request.form['address'].strip()
        qty = int(request.form['qty']); s_type = request.form['s_type']; pay_method = request.form['pay_method']
        cod_amount = float(request.form.get('cod_cash', 0) or 0)
        
        if gov in ["القاهرة", "الجيزة"]: cost = 45.0
        elif gov in ["الإسكندرية", "القليوبية"]: cost = 55.0
        else: cost = 70.0
            
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO shipments (company_code, tracking_number, client_username, receiver_name, receiver_phone, governorate, zone, address, quantity, shipment_type, payment_method, cod_amount, prepaid_amount, shipping_cost, status, created_at, created_by)
            VALUES (?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0.0, ?, 'Pending', ?, ?)
        ''', (session['company'], session['username'], r_name, r_phone, gov, zone, address, qty, s_type, pay_method, cod_amount, cost, datetime.now().strftime("%Y-%m-%d %H:%M"), session['username']))
        conn.commit()
        conn.close()
        return "<script>alert('تم تسجيل طلب الشحن وهو الآن قيد المراجعة والقبول من الإدارة!'); window.location='/client/dashboard';</script>"

    menu = '''
    <a href="/client/dashboard"><i class="fa-solid fa-table-columns me-2"></i> داشبورد شحناتي ومحفظتي</a>
    <a class="active" href="/client/add"><i class="fa-solid fa-circle-plus me-2"></i> إنشاء طلب طرد جديد ➕</a>
    <a href="/client/reports"><i class="fa-solid fa-file-invoice-dollar me-2"></i> كشوفات الحساب</a>
    '''
    
    content = '''
    <div class="card-custom">
        <h4 class="fw-bold mb-4">➕ إضافة أمر تسليم طرد جديد للمحافظات</h4>
        <form method="POST" id="addShipmentForm">
            <div class="row g-3">
                <div class="col-md-6"><label class="small mb-1 fw-bold">اسم العميل المستلم</label><input type="text" name="r_name" class="form-control" required></div>
                <div class="col-md-6"><label class="small mb-1 fw-bold">رقم تليفون المستلم (11 رقم)</label><input type="text" maxlength="11" minlength="11" name="r_phone" class="form-control" required oninput="this.value = this.value.replace(/[^0-9]/g, '')"></div>
                
                <div class="col-md-4">
                    <label class="small mb-1 fw-bold">المحافظة</label>
                    <select name="gov" id="govSelect" class="form-select" required onchange="updateZones()">
                        <option value="">-- اختر المحافظة --</option>
                        <option>القاهرة</option><option>الجيزة</option><option>الإسكندرية</option><option>القليوبية</option>
                        <option>الدقهلية</option><option>الغربية</option><option>الشرقية</option><option>المنوفية</option>
                        <option>بحيرة</option><option>كفر الشيخ</option><option>دمياط</option><option>بورسعيد</option>
                        <option>الإسماعيلية</option><option>السويس</option><option>الفيوم</option><option>بني سويف</option>
                        <option>المنيا</option><option>أسيوط</option><option>سوهاج</option><option>قنا</option>
                        <option>الأقصر</option><option>أسوان</option><option>مطروح</option><option>الوادي الجديد</option>
                        <option>البحر الأحمر</option><option>شمال سيناء</option><option>جنوب سيناء</option>
                    </select>
                </div>
                
                <div class="col-md-4">
                    <label class="small mb-1 fw-bold">المنطقة والحي</label>
                    <select name="zone" id="zoneSelect" class="form-select" required onchange="checkCustomZone()">
                        <option value="">حدد المحافظة أولاً</option>
                    </select>
                </div>
                
                <div class="col-md-4" id="customZoneDiv" style="display:none;">
                    <label class="small mb-1 fw-bold text-danger">اكتب المنطقة الفرعية يدوياً</label>
                    <input type="text" name="custom_zone" id="customZoneInput" class="form-control" placeholder="اسم المنطقة أو الزون الفرعي...">
                </div>

                <div class="col-md-4"><label class="small mb-1 fw-bold">عدد القطع</label><input type="number" name="qty" value="1" class="form-control" min="1"></div>
                <div class="col-md-12"><label class="small mb-1 fw-bold">العنوان تفصيلياً (شارع، علامة مميزة)</label><input type="text" name="address" class="form-control" required></div>
                
                <div class="col-md-6">
                    <label class="small mb-1 fw-bold">طبيعة الشحنة</label>
                    <select name="s_type" class="form-select"><option>توصيل طرد جديد</option><option>استبدال واسترجاع</option></select>
                </div>
                
                <div class="col-md-6">
                    <label class="small mb-1 fw-bold">نوع السداد والمالية</label>
                    <select name="pay_method" id="payMethodSelect" class="form-select" onchange="toggleCodField()">
                        <option>كاش عند الاستلام (COD)</option>
                        <option>مدفوع مسبقاً بالكامل (تحصيل الشحن فقط من التاجر)</option>
                        <option>مدفوع مسبقاً جزئياً (عربون وباقي كاش)</option>
                    </select>
                </div>
                
                <div class="col-md-12" id="codAmountDiv">
                    <label class="small mb-1 fw-bold text-success">المبلغ المطلوب تحصيله (جنيه مصري)</label>
                    <input type="number" name="cod_cash" id="codCashInput" value="0" class="form-control" min="0">
                </div>
                
                <div class="col-md-12 mt-4"><button type="submit" class="btn btn-success w-100 py-3 fw-bold">إرسال البوليصة لغرفة العمليات 🚀</button></div>
            </div>
        </form>
    </div>

    <script>
        const zoneData = {
            "القاهرة": ["مصر الجديدة", "مدينة نصر", "التجمع الخامس", "المعادي", "وسط البلد", "حلوان", "أخرى / منطقة فرعية"],
            "الجيزة": ["الدقي", "المهندسين", "الهرم", "فيصل", "6 أكتوبر", "أخرى / منطقة فرعية"],
            "الإسكندرية": ["سموحة", "المنتزة", "العجمي", "سيدي جابر", "أخرى / منطقة فرعية"]
        };

        function updateZones() {
            const gov = document.getElementById("govSelect").value;
            const zoneSelect = document.getElementById("zoneSelect");
            zoneSelect.innerHTML = "";
            
            if (zoneData[gov]) {
                zoneData[gov].forEach(z => {
                    let opt = document.createElement("option");
                    opt.value = z; opt.innerText = z;
                    zoneSelect.appendChild(opt);
                });
            } else {
                let opt1 = document.createElement("option"); opt1.value = "المركز الرئيسي للمحافظة"; opt1.innerText = "المركز الرئيسي للمحافظة";
                let opt2 = document.createElement("option"); opt2.value = "أخرى / منطقة فرعية"; opt2.innerText = "أخرى / منطقة فرعية";
                zoneSelect.appendChild(opt1); zoneSelect.appendChild(opt2);
            }
            checkCustomZone();
        }

        function checkCustomZone() {
            const zone = document.getElementById("zoneSelect").value;
            const div = document.getElementById("customZoneDiv");
            if (zone.includes("أخرى")) {
                div.style.display = "block";
                document.getElementById("customZoneInput").required = true;
            } else {
                div.style.display = "none";
                document.getElementById("customZoneInput").required = false;
            }
        }

        function toggleCodField() {
            const method = document.getElementById("payMethodSelect").value;
            const div = document.getElementById("codAmountDiv");
            const input = document.getElementById("codCashInput");
            if (method.includes("بالكامل")) {
                div.style.display = "none";
                input.value = "0";
            } else {
                div.style.display = "block";
            }
        }
        updateZones();
    </script>
    '''
    return render_pro_layout("إنشاء شحنة جديدة", menu, content)

@app.route('/client/reports')
def client_reports():
    if 'username' not in session or session['role'] != 'Client': return redirect('/login')
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM shipments WHERE company_code=? AND client_username=? ORDER BY id DESC", (session['company'], session['username']))
    data = cursor.fetchall()
    conn.close()
    
    menu = '''
    <a href="/client/dashboard"><i class="fa-solid fa-table-columns me-2"></i> داشبورد شحناتي ومحفظتي</a>
    <a href="/client/add"><i class="fa-solid fa-circle-plus me-2"></i> إنشاء طلب طرد جديد ➕</a>
    <a class="active" href="/client/reports"><i class="fa-solid fa-file-invoice-dollar me-2"></i> كشوفات الحساب</a>
    '''
    content = f'''
    <div class="card-custom text-center d-print-none"><h5>🖨️ طباعة كشف الرصيد الحالي</h5><button type="button" class="btn btn-success px-4" onclick="window.print()">طباعة كشف الحساب</button></div>
    <div class="card-custom"><h4>📄 كشف حساب التاجر: {session['username']}</h4><table class="table text-end mt-3"><thead><tr><th>البوليصة</th><th>المستلم</th><th>طريقة السداد</th><th>المبلغ المطلوب</th><th>حالة تسوية الأموال</th></tr></thead><tbody>
    '''
    for r in data:
        p_badge = "تم قفل الميزانية وتحويل أموالك 💵" if r[18] == 'Paid' else "تحت التجميع والتحصيل"
        content += f'<tr><td>{r[2] or "قيد المراجعة"}</td><td>{r[4]}</td><td>{r[11]}</td><td>{r[12]} ج</td><td><b>{p_badge}</b></td></tr>'
    content += '</tbody></table></div>'
    return render_pro_layout("تقرير الحساب المعتمد", menu, content)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    app.run

