"""Aplicação Flask de anúncios e adoção de animais."""

import hmac
import os
import secrets
from functools import wraps

from flask import (
    Flask, abort, flash, g, redirect, render_template, request, session, url_for,
)

from dao.animal_dao import AnimalDAO
from dao.usuario_dao import UsuarioDAO, UsuarioDuplicadoError
from database.conexao import inicializar_banco
from models.animal import Animal, ErroValidacao
from models.usuario import ErroValidacaoUsuario, Usuario


def login_required(view):
    """Protege uma rota para que somente usuários autenticados a acessem."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("usuario_id"):
            flash("Entre na sua conta para continuar.", "erro")
            return redirect(url_for("entrar"))
        return view(*args, **kwargs)
    return wrapped


def criar_app():
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    animais = AnimalDAO()
    usuarios = UsuarioDAO()

    @app.before_request
    def preparar_requisicao():
        usuario_id = session.get("usuario_id")
        g.usuario = usuarios.buscar_por_id(usuario_id) if usuario_id else None
        if usuario_id and g.usuario is None:
            session.clear()

        if request.method == "POST":
            token_esperado = session.get("_csrf_token", "")
            token_recebido = request.form.get("_csrf_token", "")
            if not token_esperado or not hmac.compare_digest(token_esperado, token_recebido):
                abort(400, description="Token de segurança inválido. Atualize a página e tente novamente.")

    @app.context_processor
    def injetar_dados_comuns():
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_urlsafe(32)
        return {"csrf_token": session["_csrf_token"], "current_user": g.get("usuario")}

    @app.route("/", methods=["GET", "POST"])
    def index():
        if request.method == "POST":
            if g.usuario is None:
                flash("Entre na sua conta para publicar um animal.", "erro")
                return redirect(url_for("entrar"))
            try:
                animal = Animal(
                    nome=request.form.get("nome", ""),
                    especie=request.form.get("especie", ""),
                    idade=request.form.get("idade", ""),
                    porte=request.form.get("porte", ""),
                    descricao=request.form.get("descricao", ""),
                )
                animais.criar(animal, g.usuario.id)
                flash(f"Anúncio de {animal.nome} publicado.", "sucesso")
            except ErroValidacao as erro:
                flash(str(erro), "erro")
            except Exception:
                app.logger.exception("Erro ao publicar animal")
                flash("Não foi possível publicar o animal. Tente novamente.", "erro")
            return redirect(url_for("index"))

        termo = request.args.get("busca", "").strip()
        especie = request.args.get("especie", "").strip()
        situacao = request.args.get("situacao", "todos").strip()
        return render_template(
            "index.html",
            animais=animais.listar(busca=termo, especie=especie, situacao=situacao),
            busca=termo,
            especie_selecionada=especie,
            situacao_selecionada=situacao,
            contadores=animais.contadores(),
        )

    @app.route("/criar-conta", methods=["GET", "POST"])
    def criar_conta():
        if g.usuario is not None:
            return redirect(url_for("minha_conta"))
        if request.method == "POST":
            try:
                usuario = Usuario(
                    nome_usuario=request.form.get("nome_usuario", ""),
                    email=request.form.get("email", ""),
                    senha=request.form.get("senha", ""),
                )
                usuarios.criar(usuario)
                session.clear()
                session.permanent = True
                session["usuario_id"] = usuario.id
                flash("Sua conta foi criada. Boas-vindas!", "sucesso")
                return redirect(url_for("minha_conta"))
            except (ErroValidacaoUsuario, UsuarioDuplicadoError) as erro:
                flash(str(erro), "erro")
            except Exception:
                app.logger.exception("Erro ao criar conta")
                flash("Não foi possível criar a conta. Tente novamente.", "erro")
        return render_template("criar_conta.html")

    @app.route("/entrar", methods=["GET", "POST"])
    def entrar():
        if g.usuario is not None:
            return redirect(url_for("minha_conta"))
        if request.method == "POST":
            identificador = request.form.get("identificador", "").strip()
            senha = request.form.get("senha", "")
            usuario = usuarios.buscar_por_login(identificador) if identificador else None
            if usuario and usuario.verificar_senha(senha):
                session.clear()
                session.permanent = True
                session["usuario_id"] = usuario.id
                flash("Você entrou na sua conta.", "sucesso")
                return redirect(url_for("minha_conta"))
            flash("Usuário/e-mail ou senha incorretos.", "erro")
        return render_template("entrar.html")

    @app.post("/sair")
    @login_required
    def sair():
        session.clear()
        flash("Você saiu da sua conta.", "sucesso")
        return redirect(url_for("index"))

    @app.get("/minha-conta")
    @login_required
    def minha_conta():
        return render_template(
            "minha_conta.html",
            publicados=animais.listar_publicados_por_usuario(g.usuario.id),
            adotados=animais.listar_adotados_por_usuario(g.usuario.id),
        )

    @app.post("/animais/<int:animal_id>/adotar")
    @login_required
    def adotar(animal_id):
        try:
            if animais.marcar_como_adotado(animal_id, g.usuario.id):
                flash("Adoção confirmada. Obrigado por dar um novo lar!", "sucesso")
            else:
                animal = animais.buscar_por_id(animal_id)
                if animal is None:
                    mensagem = "Animal não encontrado."
                elif animal.usuario_publicador_id == g.usuario.id:
                    mensagem = "Você não pode adotar seu próprio anúncio."
                else:
                    mensagem = "Este animal já foi adotado ou não está disponível."
                flash(mensagem, "erro")
        except Exception:
            app.logger.exception("Erro ao registrar adoção")
            flash("Não foi possível registrar a adoção. Tente novamente.", "erro")
        return redirect(url_for("index"))

    @app.post("/animais/<int:animal_id>/editar")
    @login_required
    def editar(animal_id):
        atual = animais.buscar_por_id(animal_id)
        if atual is None:
            flash("Animal não encontrado.", "erro")
            return redirect(url_for("index"))
        if atual.usuario_publicador_id != g.usuario.id:
            flash("Somente quem publicou o anúncio pode editá-lo.", "erro")
            return redirect(url_for("index"))
        try:
            atualizado = Animal(
                id=animal_id,
                nome=request.form.get("nome", ""),
                especie=request.form.get("especie", ""),
                idade=request.form.get("idade", ""),
                porte=request.form.get("porte", ""),
                descricao=request.form.get("descricao", ""),
                adotado=atual.adotado,
                usuario_publicador_id=g.usuario.id,
            )
            if animais.atualizar(atualizado, g.usuario.id):
                flash(f"Cadastro de {atualizado.nome} atualizado.", "sucesso")
            else:
                flash("Não foi possível atualizar o anúncio.", "erro")
        except ErroValidacao as erro:
            flash(str(erro), "erro")
        except Exception:
            app.logger.exception("Erro ao atualizar cadastro do animal")
            flash("Não foi possível atualizar o cadastro.", "erro")
        return redirect(url_for("index"))

    @app.post("/animais/<int:animal_id>/remover")
    @login_required
    def remover(animal_id):
        try:
            atual = animais.buscar_por_id(animal_id)
            if atual is None:
                flash("Animal não encontrado.", "erro")
            elif atual.usuario_publicador_id != g.usuario.id:
                flash("Somente quem publicou o anúncio pode removê-lo.", "erro")
            elif animais.remover(animal_id, g.usuario.id):
                flash("Anúncio removido.", "sucesso")
            else:
                flash("Não foi possível remover o anúncio.", "erro")
        except Exception:
            app.logger.exception("Erro ao remover anúncio")
            flash("Não foi possível remover o anúncio. Tente novamente.", "erro")
        return redirect(url_for("index"))

    return app


app = criar_app()
inicializar_banco()


if __name__ == "__main__":
    app.run(debug=False)
