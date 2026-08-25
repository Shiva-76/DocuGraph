from neo4j import GraphDatabase
from backend.core.config import settings

class Neo4jClient:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )

    def close(self):
        self.driver.close()

    def merge_document(self, document_id: str, name: str):
        query = '''
        MERGE (d:Document {id: $doc_id})
        ON CREATE SET d.name = $name
        RETURN d
        '''
        with self.driver.session() as session:
            session.run(query, doc_id=document_id, name=name)

    def merge_entities_and_relationships(self, document_id: str, entities: list, relationships: list, page_num: int):
        entity_query = '''
        MATCH (d:Document {id: $doc_id})
        UNWIND $entities AS ent
        MERGE (e:Entity {id: ent.id})
        ON CREATE SET e.type = ent.type, e.description = ent.description, e.page_num = $page_num
        MERGE (d)-[:CONTAINS]->(e)
        '''
        rel_query = '''
        UNWIND $relationships AS rel
        MATCH (src:Entity {id: rel.source_id})
        MATCH (tgt:Entity {id: rel.target_id})
        MERGE (src)-[r:RELATES_TO]->(tgt)
        ON CREATE SET r.description = rel.description, r.type = rel.type
        '''
        with self.driver.session() as session:
            if entities:
                session.run(entity_query, doc_id=document_id, entities=entities, page_num=page_num)
            if relationships:
                session.run(rel_query, relationships=relationships)

neo4j_client = Neo4jClient()
