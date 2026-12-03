import heapq
import math
from numbers import Real
import pandas as pd # Manejo de excel
import igraph as ig # Librería de grafos eficientes
import matplotlib.pyplot as plt # Librería para imágenes


class Grafos:

    def __init__(self, nombre, esDirigido, file):
        self.nombre = nombre
        self.esDirigido = esDirigido
        self.grafo = self.crearGrafoExcel(file, esDirigido) # Se pone "self" para usar métodos dentro de la 

    def crearGrafoExcel(self, file, esDirigido):

        # Pasar el Excel a DataFrame
        df = pd.read_excel(file)

        if esDirigido:
            return self.crearGrafoDirigido(df)
        else:
            return self.crearGrafoNoDirigido(df)


    @staticmethod
    def esPesoValido(peso):
        return (
            isinstance(peso, Real)
            and not isinstance(peso, bool)
            and math.isfinite(peso)
            and peso != 0
        )

    def crearGrafoDirigido(self, df):
    
            # Proceso de buscar edges y número de vértices
            edges = []
            for i in range(len(df)):
                for j in range(1, len(df.columns)):
                    if self.esPesoValido(df.iloc[i, j]) and i != j-1:
                        edges.append( (i, j-1) )
                        
        
            nVertices = len(df)
        
            # Instanciar el objeto grafo
            g = ig.Graph(nVertices, edges, directed=True)
        
            # Añadir nombres a los vértices
            for i in range(len(df)):
                g.vs[i]['name'] = df.iloc[i, 0]
        
            # Añadir el peso a las aristas
            for i in range(len(df)):
                for j in range(1, len(df.columns)):
                    if self.esPesoValido(df.iloc[i, j]) and i != j-1:
                        g.es[g.get_eid(i, j-1)]['Weight'] = df.iloc[i, j]
        
            # Retornar
            return g
    


    def crearGrafoNoDirigido(self, df):

        # Proceso de buscar edges y número de vértices
        edges = []
        for i in range(len(df)):
            for j in range(1, len(df.columns)):
                if self.esPesoValido(df.iloc[i, j]) and (j-1, i) not in edges and i != j-1:
                    edges.append( (i, j-1) )
                    

        nVertices = len(df)

        # Instanciar el objeto grafo
        g = ig.Graph(nVertices, edges)

        # Añadir nombres a los vértices
        for i in range(len(df)):
            g.vs[i]['name'] = df.iloc[i, 0]

        # Añadir el peso a las aristas
        for i in range(len(df)):
            for j in range(1, len(df.columns)):
                if self.esPesoValido(df.iloc[i, j]) and (j-1, i) not in edges and i != j-1:
                    g.es[g.get_eid(i, j-1)]['Weight'] = df.iloc[i, j]

        # Retornar
        return g



    def mostrarGrafo(self, ruta, cerrados):

        fig, ax = plt.subplots(figsize=(6, 6))

        # Colorear las aristas adyacentes a nodos cerrados
        coloresAristas = ["#000000"] * len(self.grafo.es)
        labelAristas = self.grafo.es["Weight"]

        # Colorear los nodos cerrados
        coloresVertices = []

        for vertice in self.grafo.vs:
            if vertice["name"] in cerrados:
                coloresVertices.append("#000000")
                for pairVertices in self.grafo.get_edgelist():
                    if pairVertices[0] == vertice.index or pairVertices[1] == vertice.index:
                        eid = self.grafo.get_eid(pairVertices[0], pairVertices[1])
                        coloresAristas[eid] = "#DEDEDE"
                        labelAristas[eid] = ""
            else:
                coloresVertices.append("#FF0000")

        # Colorear la ruta más corta
        if ruta is not None:
            for i in range(len(ruta) - 1):
                u = self.grafo.vs.find(name=ruta[i]).index
                v = self.grafo.vs.find(name=ruta[i + 1]).index

                if(self.esDirigido):
                    eid = self.grafo.get_eid(u, v, directed=True)
                else:
                    eid = self.grafo.get_eid(u, v)

                coloresAristas[eid] = "#00AA00"

        if(self.esDirigido):
            ig.plot(
                self.grafo,
                target=ax,
                layout="circle",
            
                vertex_size=32,
                vertex_frame_width=2.5,
                vertex_frame_color="#000000",
                vertex_color=coloresVertices,
                vertex_label=self.grafo.vs["name"],
                vertex_label_color="#616161",
                vertex_label_dist=1.5,
            
                edge_label=labelAristas,
                edge_color=coloresAristas,
                edge_label_color="#616161",
                edge_width=2,

                autocurve = True
            )
        else:
            ig.plot(
                self.grafo,
                target=ax,
                layout="circle",
            
                vertex_size=32,
                vertex_frame_width=2.5,
                vertex_frame_color="#000000",
                vertex_color=coloresVertices,
                vertex_label=self.grafo.vs["name"],
                vertex_label_color="#616161",
                vertex_label_dist=1.5,
            
                edge_label=labelAristas,
                edge_color=coloresAristas,
                edge_label_color="#616161",
                edge_width=2
            )
            

        
        # Guardar imagen
        fig.savefig("imagenGrafo.png", dpi=300, bbox_inches="tight")

        plt.show()



    # Camino más corto

    def algDijkstra(self, origen, nodosCerrados):

        pq = []

        verticesDistancia = {self.grafo.vs.find(name=origen): 0}

        predecesor = {}

        for v in self.grafo.vs:
            if v != self.grafo.vs.find(name=origen):
                verticesDistancia[v] = math.inf

        heapq.heappush(pq, (verticesDistancia[self.grafo.vs.find(name=origen)], self.grafo.vs.find(name=origen).index, self.grafo.vs.find(name=origen)))

        while len(pq) != 0:

            distancia, index, v = heapq.heappop(pq)

            if distancia <= verticesDistancia[v]:

                incidentEdges = self.grafo.incident(index)

                if(self.esDirigido):
                    incidentEdges = self.grafo.incident(index, mode="out")

                for indexEdge in incidentEdges:
                    edge = self.grafo.es[indexEdge]
                    vAdj = edge.vertex_tuple[0]
                    if vAdj == v:
                        vAdj = edge.vertex_tuple[1]

                    if vAdj["name"] not in nodosCerrados and distancia + edge["Weight"]< verticesDistancia[vAdj]:
                        verticesDistancia[vAdj] = distancia + edge["Weight"]
                        heapq.heappush(pq, (verticesDistancia[vAdj], vAdj.index, vAdj))
                        predecesor[vAdj] = v

        return predecesor, verticesDistancia



    def obtenerCamino(self, nombreOrigen, nombreDestino, predecesor):
        origen = self.grafo.vs.find(name=nombreOrigen)
        destino = self.grafo.vs.find(name=nombreDestino)

        camino = []
        actual = destino

        while actual is not None:
            camino.append(actual["name"])

            if actual == origen:
                break

            actual = predecesor[actual]

        camino.reverse()

        return camino


    def recalcularDijkstra(self, nombreOrigen, nombreDestino, rutaAnterior, distanciaAnterior, nodosCerrados):

        if nombreOrigen in nodosCerrados or nombreDestino in nodosCerrados:
            return [], math.inf

        for cerrados in nodosCerrados:
            if cerrados in rutaAnterior:
                dictRuta, distancias = self.algDijkstra(nombreOrigen, nodosCerrados)
                destino = self.grafo.vs.find(name=nombreDestino)

                distanciaNueva = distancias[destino]

                if distanciaNueva == math.inf:
                    return [], math.inf

                rutaNueva = self.obtenerCamino(nombreOrigen, nombreDestino, dictRuta)


                return rutaNueva, distanciaNueva

        return rutaAnterior, distanciaAnterior


    
    def setNombre(self, nombre):
        self.nombre = nombre

    def getNombre(self):
        return self.nombre

    def getGrafo(self):
        return self.grafo
    
    def setGrafo(self, grafo):
        self.grafo = grafo
    
    
    





