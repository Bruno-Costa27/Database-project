import warnings
warnings.filterwarnings('ignore', category=FutureWarning)
from Flask import abort, render_template, Flask
import logging
import db

APP = Flask(__name__)

# Start page
@APP.route('/')
def index():
    stats = {}
    x = db.execute('SELECT COUNT(*) AS Pilotos FROM Piloto').fetchone()
    stats.update(x)
    x = db.execute('SELECT COUNT(*) AS Equipas FROM Equipa').fetchone()
    stats.update(x)
    x = db.execute('SELECT COUNT(*) AS Campeonatos FROM Campeonato').fetchone()
    stats.update(x)
    x = db.execute('SELECT COUNT(*) AS Circuitos FROM Circuito').fetchone()
    stats.update(x)
    x = db.execute('SELECT COUNT(*) AS Corridas FROM Corrida').fetchone()
    stats.update(x)

    logging.info(stats)
    return render_template('index.html',stats=stats)

# Pilotos
@APP.route('/pilotos/')
def list_pilotos():
    pilotos = db.execute(
      '''
      select Nome, Nacionalidade, Número, Número_Corridas, Vitórias
      from piloto
      Order by Nome;
      ''').fetchall()
    return render_template('pilotos-list.html', pilotos=pilotos)


@APP.route('/pilotos/<string:nome>/')
def get_pilotos(id):
  pilotos = db.execute(
      '''
      select Nome, Nacionalidade, Número, Número_Corridas, Vitórias
      from piloto
      where nome=%s;
      ''', id).fetchone()

  if pilotos is None:
     abort(404, 'Pilotos id {} does not exist.'.format(id))

  equipas = db.execute(
      '''
      SELECT e.Nome, e.País
      FROM Piloto p join Equipa e on p.Id_Equipa=e.Id_Equipa
      WHERE p.nome = %s
      ORDER BY p.Nome
      ''', id).fetchall()

  campeonatos = db.execute(
      '''
      SELECT c.Nome, c.Temporada, c.Categoria, c.Campeão
      FROM Piloto p join Equipa e on p.Id_Equipa=e.Id_Equipa
      join Campeonato c on e.Id_Campeonato=c.Id_Campeonato
      WHERE p.nome = %s
      ORDER BY p.Nome
      ''', id).fetchall()

  corridas = db.execute(
      '''
      SELECT r.data, r.Vencedor_Qualificação, r.Vencedor_Corrida
      FROM Piloto p join Equipa e on p.Id_Equipa=e.Id_Equipa
      join Campeonato c on e.Id_Campeonato=c.Id_Campeonato
      join Corrida r on r.Id_Campeonato=c.Id_Campeonato
      WHERE p.nome = %s
      ORDER BY p.Nome
      ''', id).fetchall()

  circuitos = db.execute(
      ''' 
      SELECT i.Nome, i.País, i.Distância, i.Ano_Início, i.Ano_Fim, i.Tipo_Pista
      FROM Piloto p join Equipa e on p.Id_Equipa=e.Id_Equipa
      join Campeonato c on e.Id_Campeonato=c.Id_Campeonato
      join Corrida r on r.Id_Campeonato=c.Id_Campeonato
      join Circuito i on r.Id_Circuito=i.Id_Circuito
      WHERE p.nome = %s
      ORDER BY p.Nome
      ''', id).fetchall()

  return render_template('corridas.html', 
           pilotos=pilotos, equipas=equipas, campeonatos=campeonatos, corridas=corridas, circuitos=circuitos)

@APP.route('/piloto/search/<expr>/')
def search_piloto(expr):
  search = { 'expr': expr }
  expr = '%' + expr + '%'
  pilotos = db.execute(
      ''' 
      select Nome, Nacionalidade, Número, Número_Corridas, Vitórias
      from piloto
      where nome like %s;
      ''', expr).fetchall()
  
  return render_template('pilotos-search.html',
           search=search,pilotos=pilotos)

# Equipas
@APP.route('/equipa/')
def list_equipas():
    equipas = db.execute('''
      SELECT Nome, País
      FROM Equipa
      ORDER BY Nome
    ''').fetchall()
    return render_template('equipas-list.html', equipas=equipas)


@APP.route('/equipa/<string:nome>/')
def view_equipas(id):
  equipas = db.execute(
    '''
    SELECT Nome, País
    FROM Equipa
    WHERE Nome = %s
    ''', id).fetchone()

  if equipas is None:
     abort(404, 'equipas id {} does not exist.'.format(id))

  pilotos = db.execute(
    '''
    SELECT P.Nome
    FROM Piloto p join Equipa e on p.Id_Equipa=e.Id_Equipa
    WHERE e.Nome=%s
    ORDER BY P.Nome
    ''', id).fetchall()

  return render_template('equipas.html', 
           equipas=equipas, pilotos=pilotos)

@APP.route('/equipa/search/<expr>/')
def search_equipa(expr):
  search = { 'expr': expr }
  equipa = db.execute(
      ' SELECT Nome, País'
      ' FROM Equipa '
      ' WHERE Nome LIKE \'%' + expr + '%\''
    ).fetchall()

  return render_template('equipa-search.html', 
           search=search,equipa=equipa)


# Campeonato
@APP.route('/campeonato/')
def list_campeonato():
    campeonato = db.execute(
      '''
      SELECT Nome, Temporada, Categoria, Campeão
      FROM Campeonato
      ORDER BY Nome
      ''').fetchall()
    return render_template('campeonato-list.html', campeonato=campeonato)

@APP.route('/campeonato/<string:nome>/')
def view_campeonato(id):
  campeonato = db.execute(
    '''
    SELECT Nome, Temporada, Categoria, Campeão
    FROM Campeonato
    WHERE Nome = %s
    ''', id).fetchone()

  if campeonato is None:
     abort(404, 'Campeonato id {} does not exist.'.format(id))

  pilotos = db.execute(
    '''
    SELECT P.Nome, Nacionalidade, Número
    FROM Piloto p join Equipa e on p.Id_Equipa=e.Id_Equipa
    join Campeonato c on e.Id_Campeonato=c.Id_Campeonato
    WHERE C.nome= %s
    ''', id).fetchall()

  return render_template('campeonato.html', 
           campeonato=campeonato, pilotos=pilotos)

@APP.route('/campeonato/search/<expr>/')
def search_campeonato(expr):
  search = { 'expr': expr }
  campeonato = db.execute(
      ' SELECT Nome, Temporada, Categoria, Campeão'
      ' FROM Campeonato '
      ' WHERE Nome LIKE \'%' + expr + '%\''
    ).fetchall()

  return render_template('campeonato-search.html', 
           search=search,campeonato=campeonato)

# Corrida
@APP.route('/Corrida/')
def list_Corrida():
    Corrida = db.execute('''
      SELECT Data, Vencedor_Qualificação, Vencedor_Corrida
      FROM Corrida 
      ORDER BY Data  
    ''').fetchall()
    return render_template('Corrida-list.html', Corrida=Corrida)

@APP.route('/Corrida/<string:nome>/')
def view_Corrida(id):
  Corrida = db.execute(
    '''
    SELECT Data, Vencedor_Qualificação, Vencedor_Corrida
    FROM Corrida 
    WHERE Data = %s
    ''', id).fetchone()

  if Corrida is None:
     abort(404, 'Corrida id {} does not exist.'.format(id))

  pilotos = db.execute(
    '''
    SELECT P.Nome
    FROM Piloto p join Equipa e on p.Id_Equipa=e.Id_Equipa
    join Campeonato c on e.Id_Campeonato=c.Id_Campeonato
    join Corrida r on r.Id_Campeonato=c.Id_Campeonato
    WHERE r.Data = %s
    ORDER BY r.Data
    ''', id).fetchall()

  return render_template('Corrida.html', 
           Corrida=Corrida, pilotos=pilotos)

@APP.route('/Corrida/search/<expr>/')
def search_Corrida(expr):
  search = { 'expr': expr }
  Corrida = db.execute(
      ' SELECT Data, Vencedor_Qualificação, Vencedor_Corrida'
      ' FROM Corrida '
      ' WHERE Data LIKE \'%' + expr + '%\''
    ).fetchall()

  return render_template('Corrida-search.html', 
           search=search,Corrida=Corrida)

# Circuito
@APP.route('/Circuito/')
def list_Circuito():
    Circuito = db.execute(
      '''
      SELECT Nome, País
      FROM Circuito
      ORDER BY Nome 
    ''').fetchall()
    return render_template('Circuito-list.html', Circuito=Circuito)


@APP.route('/Circuito/<string:nome>/')
def view_Circuito(id):
  Circuito = db.execute(
    '''
    SELECT Nome, País, Distância, Ano_Início, Ano_Fim, Tipo_Pista 
    FROM Circuito 
    WHERE Nome = %s
    ''', id).fetchone()

  if Circuito is None:
     abort(404, 'Circuito id {} does not exist.'.format(id))

  Pilotos = db.execute(
    '''
    SELECT P.Nome
    FROM Piloto p join Equipa e on p.Id_Equipa=e.Id_Equipa
    join Campeonato c on e.Id_Campeonato=c.Id_Campeonato
    join Corrida r on r.Id_Campeonato=c.Id_Campeonato
    join Circuito i on r.Id_Circuito=i.Id_Circuito
    WHERE i.Nome = %s
    ORDER BY i.Nome
    ''', id).fetchall()

  return render_template('Circuito.html', 
           Circuito=Circuito, Pilotos=Pilotos)
 
@APP.route('/Circuito/search/<expr>/')
def search_Circuito(expr):
  search = { 'expr': expr }
  Circuito = db.execute(
      ' SELECT Nome, País, Distância, Ano_Início, Ano_Fim, Tipo_Pista '
      ' FROM Circuito '
      ' WHERE Nome LIKE \'%' + expr + '%\''
    ).fetchall()

  return render_template('Circuito-search.html', 
           search=search,Circuito=Circuito)