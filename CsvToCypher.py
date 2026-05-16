import csv

def format_cypher_value(raw_text):
    """Formate une valeur CSV pour une injection Cypher sécurisée."""
    cleaned = str(raw_text).strip()
    if not cleaned:
        return "''"
    is_numeric = cleaned.replace('.', '', 1).replace('-', '', 1).isdigit()
    return cleaned if is_numeric else f"'{cleaned.replace(chr(39), '')}'"

cypher_statements = []

#Commandes Cypher pour les équipes
with open('teams.csv', encoding='utf-8') as teams_file:
    for team_row in csv.DictReader(teams_file):
        team_id = format_cypher_value(team_row['TEAM_ID'])
        team_name = format_cypher_value(team_row['NICKNAME'])
        city_name = format_cypher_value(team_row['CITY'])
        arena_name = format_cypher_value(team_row['ARENA'])
        owner_name = format_cypher_value(team_row['OWNER'])
        manager_name = format_cypher_value(team_row['GENERALMANAGER'])
        coach_name = format_cypher_value(team_row['HEADCOACH'])
        affiliate_name = format_cypher_value(team_row['DLEAGUEAFFILIATION'])

        cypher_statements += [f"MERGE (team:Team {{id:{team_id}, name:{team_name}}});",f"MERGE (city:City {{name:{city_name}}}) MERGE (team)-[:LOCATED_IN]->(city);",f"MERGE (arena:Arena {{name:{arena_name}}}) MERGE (team)-[:PLAYS_IN]->(arena);",f"MERGE (owner:Person {{name:{owner_name}}}) MERGE (team)-[:OWNED_BY]->(owner);",f"MERGE (manager:Person {{name:{manager_name}}}) MERGE (team)-[:MANAGED_BY]->(manager);",f"MERGE (coach:Person {{name:{coach_name}}}) MERGE (team)-[:COACHED_BY]->(coach);",f"MERGE (affiliate:GLeague {{name:{affiliate_name}}}) MERGE (team)-[:HAS_AFFILIATE]->(affiliate);"]

#Commandes Cypher pour les joueurs
with open('players.csv', encoding='utf-8') as players_file:
    for player_row in csv.DictReader(players_file):
        if player_row['PLAYER_NAME'] == 'PLAYER_NAME': 
            continue
        player_id = format_cypher_value(player_row['PLAYER_ID'])
        player_name = format_cypher_value(player_row['PLAYER_NAME'])
        player_team_id = format_cypher_value(player_row['TEAM_ID'])
        cypher_statements.append(f"MERGE (player:Player {{id:{player_id}, name:{player_name}}})-[:PLAYS_FOR]->(:Team {{id:{player_team_id}}});")

#Commandes Cypher pour les matchs
with open('games.csv', encoding='utf-8') as games_file:
    for game_row in csv.DictReader(games_file):
        if game_row['GAME_ID'] == 'GAME_ID': 
            continue
        game_id = format_cypher_value(game_row['GAME_ID'])
        game_date = format_cypher_value(game_row['GAME_DATE_EST'])
        home_team_id = format_cypher_value(game_row['HOME_TEAM_ID'])
        visitor_team_id = format_cypher_value(game_row['VISITOR_TEAM_ID'])
        season_year = format_cypher_value(game_row['SEASON'])
        home_wins_flag = format_cypher_value(game_row['HOME_TEAM_WINS'])

        winning_team_id = home_team_id if home_wins_flag == '1' else visitor_team_id
        losing_team_id = visitor_team_id if home_wins_flag == '1' else home_team_id

        cypher_statements += [f"MERGE (game:Game {{id:{game_id}, date:{game_date}}});",f"MERGE (season:Season {{year:{season_year}}}) MERGE (game)-[:OCCURS_IN]->(season);",f"MERGE (home:Team {{id:{home_team_id}}})-[:HOSTS]->(game);",f"MERGE (visitor:Team {{id:{visitor_team_id}}})-[:VISITS]->(game);",f"MERGE (winner:Team {{id:{winning_team_id}}})-[:WINS]->(game);",f"MERGE (loser:Team {{id:{losing_team_id}}})-[:LOSES]->(game);",f"MERGE (season_team:Team {{id:{home_team_id}}})-[:PARTICIPATES_IN_SEASON]->(season);"]

#Création de nba.cypher
with open('nba.cypher', 'w', encoding='utf-8') as output_file:
    output_file.write('\n'.join(cypher_statements))
print(f"{len(cypher_statements)} commandes Cypher générées dans 'nba.cypher'.")
