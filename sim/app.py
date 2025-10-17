from flask import Flask, render_template, request, redirect, url_for, session, make_response, abort
from datetime import timedelta, datetime
import os

app = Flask(__name__)
app.secret_key = 'segredo'
app.config['SECRET_KEY'] = 'uma-chave-estrangeira-muito-segura'
app.permanent_session_lifetime = timedelta(minutes=30)

USUARIO_FIXO = 'admin'
SENHA_FIXA = '123'

NOTICIAS = {
    'Esportes': ['Jogo termina empatado', 'Time vence campeonato', 'Nova contratação anunciada'],
    'Entretenimento': ['Filme bate recorde', 'Cantor lança álbum novo', 'Festival confirmado'],
    'Lazer': ['Parque será reaberto', 'Evento ao ar livre', 'Nova trilha ecológica']
}

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nome = request.form['usuario']
        senha = request.form['senha']
        if nome == USUARIO_FIXO and senha == SENHA_FIXA:
            session['usuario'] = nome
            session['visitas'] = 0
            return redirect(url_for('bemvindo'))
        else:
            erro = 'Usuário ou senha inválidos'
            return render_template('login.html', erro=erro, tema=tema_cookie())
    return render_template('login.html', erro='', tema=tema_cookie())

@app.route('/bemvindo')
def bemvindo():
    if 'usuario' not in session:
        return redirect(url_for('login'))

    session['visitas'] += 1
    categoria = request.cookies.get('categoria', 'Esportes')
    noticias = NOTICIAS.get(categoria, [])
    return render_template('bemvindo.html', usuario=session['usuario'], visitas=session['visitas'], categoria=categoria, noticias=noticias, tema=tema_cookie())

@app.route('/noticias', methods=['POST'])
def noticias():
    categoria = request.form.get('categoria', 'Esportes')
    resp = make_response(redirect(url_for('bemvindo')))
    expires = datetime.utcnow() + timedelta(minutes=30)
    resp.set_cookie('categoria', categoria, expires=expires)
    return resp

@app.route('/noticia/<titulo>')
def ver_noticia(titulo):
    return render_template('noticia.html', titulo=titulo, tema=tema_cookie())

@app.route('/tema', methods=['POST'])
def tema():
    escolha = request.form.get('tema', 'claro')
    resp = make_response(redirect(request.referrer or url_for('bemvindo')))
    expires = datetime.utcnow() + timedelta(minutes=30)
    resp.set_cookie('tema', escolha, expires=expires)
    return resp

@app.route('/logout')
def logout():
    session.clear()
    resp = make_response(redirect(url_for('login')))
    resp.delete_cookie('categoria')
    return resp

def tema_cookie():
    return request.cookies.get('tema', 'claro')


@app.route("/formulário", methods = ['GET' , 'POST'])
def formulário():
    if request.method == 'POST' :
        nome = request.form.get('nome')

        email = request.form.get('email')

        print(f"Dados recebidos do formulário: Nome = {nome}, Email = {email}")

        flash = ("obrigado por se cadastrar , {nome}! " , "sucess")

        return redirect(url_for('formulário'))

    return render_template('formulário.html')

@app.route('/area-restrita')
def area_restrita():
    print("tentativa de acesso a área restrita sem autenticação.")
    abort(401)

def pagina_nao_encontrada(error):
    return render_template('404.html') , 404

@app.errorhandler(401)
def nao_autorizado(error):
    return render_template('401.html') , 401

@app.errorhandler(403)
def acesso_proibido(error):
    return render_template('403.html') , 403

@app.route('/produtos')
def listar_produtos_paginados():
    page = request.args.get('page',1 , type=int)
    per_page = 5 #itens por página

    start = (page - 1) * per_page
    end = start + per_page
    total_pages = math.ceil(len(PRODUTOS) / per_page)
    produtos_da_pagina = PRODUTOS[start:end]
    return render_template('produtos.html')
         
if __name__ == '__main__':
    app.run(debug=True)