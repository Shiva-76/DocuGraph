import json
from google import genai
from backend.core.config import settings
from backend.db.neo4j_client import neo4j_client
from backend.models.schemas import GraphResult, EntitySchema, RelationshipSchema

class Neo4jRetriever:
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)

    def search_graph(self, query: str) -> GraphResult:
        prompt = f'''System: You are an expert Neo4j Cypher developer.
Convert the user's natural language query into a valid Cypher query for a Neo4j database.
The database schema is as follows:
Nodes: Document {{id, name}}, Entity {{id, type, description, page_num}}
Relationships: (Document)-[:CONTAINS]->(Entity), (Entity)-[:RELATES_TO {{description, type}}]->(Entity)

Your goal is to fetch a relevant subgraph (entities and relationships) that helps answer the query.
Return STRICTLY the raw Cypher query as text. Do not wrap in markdown or json blocks.

User Query: {query}
'''

        try:
            response = self.client.models.generate_content(
                model='gemini-3.6-flash',
                contents=[prompt],
            )
            cypher_query = response.text.strip()
            
            # Remove markdown if the model hallucinated it
            if cypher_query.startswith("```cypher"):
                cypher_query = cypher_query[9:]
            if cypher_query.startswith("```"):
                cypher_query = cypher_query[3:]
            if cypher_query.endswith("```"):
                cypher_query = cypher_query[:-3]
            cypher_query = cypher_query.strip()
            
            print(f"Generated Cypher: {cypher_query}")
            
            # Execute query
            with neo4j_client.driver.session() as session:
                result = session.run(cypher_query)
                records = list(result)
            
            # Parse result into GraphResult
            entities_map = {}
            relationships = []
            
            for record in records:
                # Naive parsing: extract nodes and relationships from the record values
                for value in record.values():
                    if hasattr(value, 'labels'): # It's a node
                        if "Entity" in value.labels:
                            ent_id = value.get("id")
                            if ent_id and ent_id not in entities_map:
                                entities_map[ent_id] = EntitySchema(
                                    id=ent_id,
                                    type=value.get("type", "Unknown"),
                                    description=value.get("description", ""),
                                    page_num=value.get("page_num")
                                )
                    elif hasattr(value, 'start_node'): # It's a relationship
                        if value.type == "RELATES_TO":
                            relationships.append(RelationshipSchema(
                                source_id=value.start_node.get("id", ""),
                                target_id=value.end_node.get("id", ""),
                                type=value.get("type", ""),
                                description=value.get("description", "")
                            ))

            return GraphResult(
                entities=list(entities_map.values()),
                relationships=relationships
            )
            
        except Exception as e:
            print(f"Error in Neo4j retrieval: {e}")
            return GraphResult(entities=[], relationships=[])

neo4j_retriever = Neo4jRetriever()
