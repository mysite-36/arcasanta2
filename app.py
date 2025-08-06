from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
import json
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'santuario-erp-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///santuario_erp.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelos do Banco de Dados
class Filial(db.Model):
    __tablename__ = 'filiais'
    id_filial = db.Column(db.Integer, primary_key=True)
    nome_filial = db.Column(db.String(255), nullable=False)
    responsavel = db.Column(db.String(255), nullable=False)
    contato = db.Column(db.String(255))
    endereco = db.Column(db.Text)
    saldo_atual = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id_usuario = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False)
    perfil = db.Column(db.String(50), nullable=False)
    filial_id = db.Column(db.Integer, db.ForeignKey('filiais.id_filial'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Membro(db.Model):
    __tablename__ = 'membros'
    id_membro = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(255), nullable=False)
    data_nascimento = db.Column(db.Date)
    funcao = db.Column(db.String(255))
    historico = db.Column(db.Text)
    filial_id = db.Column(db.Integer, db.ForeignKey('filiais.id_filial'))
    foto_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Campanha(db.Model):
    __tablename__ = 'campanhas'
    id_campanha = db.Column(db.Integer, primary_key=True)
    nome_campanha = db.Column(db.String(255), nullable=False)
    meta = db.Column(db.Float, nullable=False)
    arrecadado = db.Column(db.Float, default=0.0)
    data_inicio = db.Column(db.Date, nullable=False)
    data_fim = db.Column(db.Date, nullable=False)
    filial_id = db.Column(db.Integer, db.ForeignKey('filiais.id_filial'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Doacao(db.Model):
    __tablename__ = 'doacoes'
    id_doacao = db.Column(db.Integer, primary_key=True)
    membro_id = db.Column(db.Integer, db.ForeignKey('membros.id_membro'))
    campanha_id = db.Column(db.Integer, db.ForeignKey('campanhas.id_campanha'))
    valor = db.Column(db.Float, nullable=False)
    data_doacao = db.Column(db.Date, nullable=False)
    metodo_pagamento = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Evento(db.Model):
    __tablename__ = 'eventos'
    id_evento = db.Column(db.Integer, primary_key=True)
    nome_evento = db.Column(db.String(255), nullable=False)
    descricao = db.Column(db.Text)
    tipo = db.Column(db.String(50), nullable=False)
    data_evento = db.Column(db.DateTime, nullable=False)
    filial_id = db.Column(db.Integer, db.ForeignKey('filiais.id_filial'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Voluntario(db.Model):
    __tablename__ = 'voluntarios'
    id_voluntario = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(255), nullable=False)
    area_atuacao = db.Column(db.String(255))
    contato = db.Column(db.String(255))
    escala = db.Column(db.Text)  # JSON string
    filial_id = db.Column(db.Integer, db.ForeignKey('filiais.id_filial'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Notificacao(db.Model):
    __tablename__ = 'notificacoes'
    id_notificacao = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(255), nullable=False)
    mensagem = db.Column(db.Text, nullable=False)
    data_envio = db.Column(db.DateTime, default=datetime.utcnow)
    tipo = db.Column(db.String(50), nullable=False)
    usuario_destino = db.Column(db.Integer, db.ForeignKey('usuarios.id_usuario'))
    status = db.Column(db.String(20), default='nao_lida')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Rotas de Autenticação
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def api_login():
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'message': 'Dados não fornecidos'
            }), 400
        
        email = data.get('email', '').strip()
        senha = data.get('senha', '')
        
        if not email or not senha:
            return jsonify({
                'success': False,
                'message': 'Email e senha são obrigatórios'
            }), 400
        
        usuario = Usuario.query.filter_by(email=email).first()
        
        if usuario and check_password_hash(usuario.senha, senha):
            session['user_id'] = usuario.id_usuario
            session['user_name'] = usuario.nome
            session['user_perfil'] = usuario.perfil
            session['user_filial'] = usuario.filial_id
            
            return jsonify({
                'success': True,
                'message': 'Login realizado com sucesso!',
                'user': {
                    'id': usuario.id_usuario,
                    'nome': usuario.nome,
                    'email': usuario.email,
                    'perfil': usuario.perfil,
                    'filial_id': usuario.filial_id
                }
            })
        
        return jsonify({
            'success': False,
            'message': 'Email ou senha incorretos'
        }), 401
        
    except Exception as e:
        print(f"Erro no login: {e}")
        return jsonify({
            'success': False,
            'message': 'Erro interno do servidor'
        }), 500

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Rotas do Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/api/dashboard-stats')
def dashboard_stats():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    # Estatísticas gerais
    total_membros = Membro.query.count()
    total_doacoes = db.session.query(db.func.sum(Doacao.valor)).scalar() or 0
    total_filiais = Filial.query.count()
    proximos_eventos = Evento.query.filter(Evento.data_evento >= datetime.now()).count()
    
    # Doações por mês (últimos 6 meses)
    doacoes_por_mes = []
    for i in range(6):
        mes = datetime.now().month - i
        ano = datetime.now().year
        if mes <= 0:
            mes += 12
            ano -= 1
        
        total_mes = db.session.query(db.func.sum(Doacao.valor)).filter(
            db.extract('month', Doacao.data_doacao) == mes,
            db.extract('year', Doacao.data_doacao) == ano
        ).scalar() or 0
        
        doacoes_por_mes.append({
            'mes': f"{mes:02d}/{ano}",
            'valor': float(total_mes)
        })
    
    doacoes_por_mes.reverse()
    
    return jsonify({
        'totalMembros': total_membros,
        'totalDoacoes': float(total_doacoes),
        'totalFiliais': total_filiais,
        'proximosEventos': proximos_eventos,
        'doacoesPorMes': doacoes_por_mes
    })

# Rotas de Membros
@app.route('/membros')
def membros():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('membros.html')

@app.route('/api/membros')
def api_membros():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    membros = db.session.query(
        Membro.id_membro,
        Membro.nome,
        Membro.data_nascimento,
        Membro.funcao,
        Membro.historico,
        Membro.foto_url,
        Filial.nome_filial
    ).join(Filial, Membro.filial_id == Filial.id_filial).all()
    
    membros_list = []
    for membro in membros:
        idade = None
        if membro.data_nascimento:
            hoje = date.today()
            idade = hoje.year - membro.data_nascimento.year
            if hoje.month < membro.data_nascimento.month or (hoje.month == membro.data_nascimento.month and hoje.day < membro.data_nascimento.day):
                idade -= 1
        
        membros_list.append({
            'id': membro.id_membro,
            'nome': membro.nome,
            'data_nascimento': membro.data_nascimento.isoformat() if membro.data_nascimento else None,
            'idade': idade,
            'funcao': membro.funcao,
            'historico': membro.historico,
            'foto_url': membro.foto_url,
            'filial': membro.nome_filial
        })
    
    return jsonify(membros_list)

@app.route('/api/membros', methods=['POST'])
def criar_membro():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    data = request.get_json()
    
    novo_membro = Membro(
        nome=data['nome'],
        data_nascimento=datetime.strptime(data['data_nascimento'], '%Y-%m-%d').date() if data.get('data_nascimento') else None,
        funcao=data.get('funcao'),
        historico=data.get('historico'),
        filial_id=session['user_filial'],
        foto_url=data.get('foto_url')
    )
    
    db.session.add(novo_membro)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Membro cadastrado com sucesso!'})

# Rotas de Doações
@app.route('/doacoes')
def doacoes():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('doacoes.html')

@app.route('/api/campanhas')
def api_campanhas():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    campanhas = db.session.query(
        Campanha.id_campanha,
        Campanha.nome_campanha,
        Campanha.meta,
        Campanha.arrecadado,
        Campanha.data_inicio,
        Campanha.data_fim,
        Filial.nome_filial
    ).join(Filial, Campanha.filial_id == Filial.id_filial).all()
    
    campanhas_list = []
    for campanha in campanhas:
        status = 'ativa' if campanha.data_fim >= date.today() else 'concluida'
        progresso = (campanha.arrecadado / campanha.meta * 100) if campanha.meta > 0 else 0
        
        campanhas_list.append({
            'id': campanha.id_campanha,
            'nome': campanha.nome_campanha,
            'meta': float(campanha.meta),
            'arrecadado': float(campanha.arrecadado),
            'data_inicio': campanha.data_inicio.isoformat(),
            'data_fim': campanha.data_fim.isoformat(),
            'filial': campanha.nome_filial,
            'status': status,
            'progresso': round(progresso, 1)
        })
    
    return jsonify(campanhas_list)

@app.route('/api/doacoes')
def api_doacoes():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    doacoes = db.session.query(
        Doacao.id_doacao,
        Doacao.valor,
        Doacao.data_doacao,
        Doacao.metodo_pagamento,
        Membro.nome.label('doador'),
        Campanha.nome_campanha.label('campanha')
    ).join(Membro, Doacao.membro_id == Membro.id_membro)\
     .join(Campanha, Doacao.campanha_id == Campanha.id_campanha)\
     .order_by(Doacao.data_doacao.desc()).all()
    
    doacoes_list = []
    for doacao in doacoes:
        doacoes_list.append({
            'id': doacao.id_doacao,
            'valor': float(doacao.valor),
            'data': doacao.data_doacao.isoformat(),
            'metodo': doacao.metodo_pagamento,
            'doador': doacao.doador,
            'campanha': doacao.campanha
        })
    
    return jsonify(doacoes_list)

# Rotas de Eventos
@app.route('/eventos')
def eventos():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('eventos.html')

@app.route('/api/eventos')
def api_eventos():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    eventos = db.session.query(
        Evento.id_evento,
        Evento.nome_evento,
        Evento.descricao,
        Evento.tipo,
        Evento.data_evento,
        Filial.nome_filial
    ).join(Filial, Evento.filial_id == Filial.id_filial)\
     .order_by(Evento.data_evento.asc()).all()
    
    eventos_list = []
    for evento in eventos:
        eventos_list.append({
            'id': evento.id_evento,
            'nome': evento.nome_evento,
            'descricao': evento.descricao,
            'tipo': evento.tipo,
            'data': evento.data_evento.isoformat(),
            'filial': evento.nome_filial
        })
    
    return jsonify(eventos_list)

# Rotas de Notificações
@app.route('/notificacoes')
def notificacoes():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('notificacoes.html')

@app.route('/api/notificacoes')
def api_notificacoes():
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    notificacoes = Notificacao.query.filter_by(usuario_destino=session['user_id'])\
                                   .order_by(Notificacao.data_envio.desc()).all()
    
    notificacoes_list = []
    for notif in notificacoes:
        notificacoes_list.append({
            'id': notif.id_notificacao,
            'titulo': notif.titulo,
            'mensagem': notif.mensagem,
            'tipo': notif.tipo,
            'data_envio': notif.data_envio.isoformat(),
            'status': notif.status
        })
    
    return jsonify(notificacoes_list)

# Função para inicializar o banco de dados
def init_db():
    with app.app_context():
        db.create_all()
        
        # Verificar se já existem dados
        if Usuario.query.count() == 0:
            # Criar filiais
            filial1 = Filial(
                nome_filial='Matriz Central',
                responsavel='Pastor João Silva',
                contato='(11) 99999-0001',
                endereco='Rua da Fé, 123 - Centro',
                saldo_atual=15000.00
            )
            filial2 = Filial(
                nome_filial='Filial Norte',
                responsavel='Pastor Maria Santos',
                contato='(11) 99999-0002',
                endereco='Av. Esperança, 456 - Norte',
                saldo_atual=8500.00
            )
            
            db.session.add(filial1)
            db.session.add(filial2)
            db.session.commit()
            
            # Criar usuário admin
            admin = Usuario(
                nome='Admin Sistema',
                email='admin@santuario.com',
                senha=generate_password_hash('senha123'),
                perfil='administrador',
                filial_id=filial1.id_filial
            )
            
            gestor = Usuario(
                nome='João Silva',
                email='joao@santuario.com',
                senha=generate_password_hash('senha123'),
                perfil='gestor',
                filial_id=filial1.id_filial
            )
            
            db.session.add(admin)
            db.session.add(gestor)
            db.session.commit()
            
            # Criar membros de exemplo
            membro1 = Membro(
                nome='José da Silva',
                data_nascimento=date(1980, 5, 15),
                funcao='Diácono',
                historico='Membro ativo há 10 anos',
                filial_id=filial1.id_filial
            )
            
            membro2 = Membro(
                nome='Ana Costa',
                data_nascimento=date(1975, 8, 22),
                funcao='Líder de Louvor',
                historico='Coordena o ministério de música',
                filial_id=filial1.id_filial
            )
            
            db.session.add(membro1)
            db.session.add(membro2)
            db.session.commit()
            
            # Criar campanhas
            campanha1 = Campanha(
                nome_campanha='Reforma do Templo',
                meta=50000.00,
                arrecadado=32000.00,
                data_inicio=date(2024, 1, 1),
                data_fim=date(2024, 12, 31),
                filial_id=filial1.id_filial
            )
            
            db.session.add(campanha1)
            db.session.commit()
            
            # Criar doações
            doacao1 = Doacao(
                membro_id=membro1.id_membro,
                campanha_id=campanha1.id_campanha,
                valor=500.00,
                data_doacao=date.today(),
                metodo_pagamento='PIX'
            )
            
            db.session.add(doacao1)
            db.session.commit()
            
            print("Banco de dados inicializado com dados de exemplo!")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
