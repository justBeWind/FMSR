



import xml.etree.ElementTree as ET
import networkx as nx

class XmlSemTree:
    """_summary_
    """    
    
    
    
    
    def __init__(self, path):
        self.longest_path_length = 6
        self.tags = []
        self.tree = ET.parse(path)
        self.graph = nx.DiGraph()
        semantic_tree = self.tree.getroot()
        for child in semantic_tree:
            if child.tag == "root":
                self.root = child
                self.__build_graph(child)
        if not nx.is_directed_acyclic_graph(self.graph):
            raise ValueError("The graph is not a directed acyclic graph")
        

    def __build_graph(self, root):
        self.graph.add_node("root")
        for child in root:  
            if child.tag == "node":
                self.graph.add_node(child.attrib["type"])
                self.graph.add_edge("root", child.attrib["type"])
                self.tags.append(child.attrib["type"])
                for subchild in child:
                    if subchild.tag == "category":
                        subtag = child.attrib["type"] + "=" + subchild.attrib["type"]
                        self.graph.add_node(subtag)
                        self.graph.add_edge(child.attrib["type"], subtag)
                        for subsubchild in subchild:
                            if subsubchild.tag == "leaf":
                                subsubtag = "leaf" + child.attrib["type"] + "="  + subsubchild.attrib["type"]
                                self.graph.add_node(subsubtag)
                                self.graph.add_edge(subtag, subsubtag)
                    
                    if subchild.tag == "leaf":
                        subtag = "leaf" + child.attrib["type"] + "=" + subchild.attrib["type"]
                        self.graph.add_node(subtag)
                        self.graph.add_edge(child.attrib["type"], subtag)
    
    def get_sem_tags(self):
        return self.tags
    
    def has_tag(self, tag:str) -> bool:
        return self.graph.has_node("leaf" + tag)
    
    def get_similiarity(self, tag1:str, tag2:str) -> float|None:
        tag1 = "leaf" + tag1
        tag2 = "leaf" + tag2
        if not self.graph.has_node(tag1) or not self.graph.has_node(tag2):
            return None
        lowest_common_ancestor = nx.lowest_common_ancestor(self.graph, tag1, tag2)
        distance = nx.shortest_path_length(self.graph, "root", tag2) +nx.shortest_path_length(self.graph, "root", tag1)  - 2 * nx.shortest_path_length(self.graph, "root", lowest_common_ancestor)
        return 1 - distance / self.longest_path_length
