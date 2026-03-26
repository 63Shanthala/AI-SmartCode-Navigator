# code_summarizer/graph_generator.py

import ast
import networkx as nx
import matplotlib.pyplot as plt
import streamlit as st
from collections import defaultdict

class DependencyGraphBuilder(ast.NodeVisitor):
    def __init__(self):
        self.graph = nx.DiGraph()
        self.current_scope = []
        self.user_defined_functions = set()
        self.user_defined_classes = set()
        self.call_counts = defaultdict(int)
        
    def visit_FunctionDef(self, node):
        """Visit function definitions"""
        self.user_defined_functions.add(node.name)
        self.current_scope.append(node.name)
        self.graph.add_node(node.name, node_type='function')
        self.generic_visit(node)
        self.current_scope.pop()

    def visit_ClassDef(self, node):
        """Visit class definitions"""
        self.user_defined_classes.add(node.name)
        self.current_scope.append(node.name)
        self.graph.add_node(node.name, node_type='class')
        for base in node.bases:
            if isinstance(base, ast.Name):
                self.graph.add_edge(base.id, node.name, relationship='inherits')
        self.generic_visit(node)
        self.current_scope.pop()

    def visit_Call(self, node):
        """Visit function calls"""
        if self.current_scope:
            caller = self.current_scope[-1]
            callee = None
            
            if isinstance(node.func, ast.Name):
                callee = node.func.id
            elif isinstance(node.func, ast.Attribute):
                callee = node.func.attr
                
            if callee and (callee in self.user_defined_functions or 
                          callee in self.user_defined_classes):
                edge = (caller, callee)
                self.call_counts[edge] += 1
                if not self.graph.has_edge(caller, callee):
                    self.graph.add_edge(caller, callee, weight=1, relationship='calls')
                else:
                    self.graph[caller][callee]['weight'] += 1
                
        self.generic_visit(node)


def build_dependency_graph_from_code(source_code, show_all=False, max_nodes=15):
    """
    Builds a clean dependency graph showing function call relationships.
    
    Args:
        source_code (str): Python source code to analyze
        show_all (bool): If False, filters to most connected functions
        max_nodes (int): Maximum number of nodes to display
        
    Returns:
        matplotlib.figure.Figure: The generated graph figure
    """
    
    if not source_code or source_code.strip() == "":
        st.error("❌ Error: No code provided. Please enter some Python code.")
        raise ValueError("Source code cannot be empty")
    
    try:
        tree = ast.parse(source_code)
    except SyntaxError as e:
        error_msg = f"""
        ❌ **Syntax Error in Your Code**
        
        **Error:** {str(e.msg)}
        **Line:** {e.lineno}
        **Column:** {e.offset}
        
        **Problem at:**
```python
        {e.text.strip() if e.text else 'Unknown'}
```
        """
        st.error(error_msg)
        raise SyntaxError(f"Syntax error at line {e.lineno}: {e.msg}")
    except Exception as e:
        st.error(f"❌ **Parsing Error:** Unable to parse the code. {str(e)}")
        raise Exception(f"Failed to parse code: {str(e)}")
    
    try:
        builder = DependencyGraphBuilder()
        builder.visit(tree)
        
        if len(builder.graph.nodes()) == 0:
            st.warning("⚠️ **No Functions or Classes Found**")
            fig, ax = plt.subplots(figsize=(14, 10))
            fig.patch.set_facecolor('white')
            ax.set_facecolor('white')
            ax.text(0.5, 0.5, 'No functions or classes to display\nAdd some function/class definitions', 
                    ha='center', va='center', fontsize=16, color='#7F8C8D')
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.axis('off')
            plt.tight_layout()
            return fig
        
        original_count = len(builder.graph.nodes())
        
        # Remove isolated nodes
        isolated_nodes = list(nx.isolates(builder.graph))
        if isolated_nodes and not show_all:
            builder.graph.remove_nodes_from(isolated_nodes)
            if isolated_nodes:
                st.info(f"ℹ️ Filtered out {len(isolated_nodes)} isolated functions")
        
        # Keep most connected nodes if too many
        if len(builder.graph.nodes()) > max_nodes and not show_all:
            node_importance = {}
            for n in builder.graph.nodes():
                in_degree = builder.graph.in_degree(n)
                out_degree = builder.graph.out_degree(n)
                node_importance[n] = in_degree + out_degree
            
            sorted_nodes = sorted(node_importance.items(), key=lambda x: x[1], reverse=True)
            nodes_to_keep = [n for n, _ in sorted_nodes[:max_nodes]]
            builder.graph = builder.graph.subgraph(nodes_to_keep).copy()
            st.info(f"ℹ️ Showing top {max_nodes} most connected functions (out of {original_count})")
        
        # Create figure with white background
        fig = plt.figure(figsize=(20, 14))
        fig.patch.set_facecolor('white')
        ax = fig.add_subplot(111)
        ax.set_facecolor('white')
        
        # Use hierarchical layout for clear structure
        try:
            layers = list(nx.topological_generations(builder.graph))
            pos = {}
            y_gap = 2.5
            
            # Calculate the total height needed
            total_height = len(layers) * y_gap
            
            for i, layer in enumerate(layers):
                y = -i * y_gap
                # Calculate x positions to center each layer
                num_nodes = len(layer)
                if num_nodes == 1:
                    x_positions = [0]
                else:
                    total_width = min(6.0, num_nodes * 1.5)
                    x_gap = total_width / (num_nodes - 1)
                    x_positions = [-total_width/2 + j * x_gap for j in range(num_nodes)]
                
                for node, x in zip(sorted(layer), x_positions):
                    pos[node] = (x, y)
            
            # Add layer labels on the left
            layer_labels = ['ENTRY POINT', 'MAIN CONTROLLERS', 'CORE FUNCTIONS', 'UTILITY FUNCTIONS']
            for i, label in enumerate(layer_labels[:len(layers)]):
                ax.text(-4.0, -i * y_gap, label, 
                       fontsize=11, 
                       color='#95A5A6', 
                       weight='bold', 
                       style='italic', 
                       va='center',
                       ha='right')
                
        except:
            # Fallback to spring layout if topological sort fails
            pos = nx.spring_layout(builder.graph, k=3, iterations=100, seed=42, scale=3)
        
        # Separate nodes by type
        function_nodes = [n for n, d in builder.graph.nodes(data=True) 
                         if d.get('node_type') == 'function']
        class_nodes = [n for n, d in builder.graph.nodes(data=True) 
                      if d.get('node_type') == 'class']
        
        # Calculate node sizes based on connections
        node_sizes = {}
        for node in builder.graph.nodes():
            connections = builder.graph.in_degree(node) + builder.graph.out_degree(node)
            node_sizes[node] = 5000 + (connections * 800)
        
        # Draw edges with clear arrows
        edges = builder.graph.edges()
        edge_weights = [builder.graph[u][v].get('weight', 1) for u, v in edges]
        max_weight = max(edge_weights) if edge_weights else 1
        
        for (u, v), weight in zip(edges, edge_weights):
            # Edge styling based on frequency
            width = 4 + (weight / max_weight) * 6
            alpha = 0.4 + (weight / max_weight) * 0.4
            
            nx.draw_networkx_edges(
                builder.graph, pos,
                edgelist=[(u, v)],
                edge_color='#5D6D7E',
                width=width,
                alpha=alpha,
                arrows=True,
                arrowstyle='-|>',
                arrowsize=30,
                connectionstyle='arc3,rad=0.15',
                node_size=[node_sizes.get(n, 5000) for n in builder.graph.nodes()],
                ax=ax
            )
        
        # Draw class nodes (green squares)
        if class_nodes:
            class_size_list = [node_sizes[n] for n in class_nodes]
            nx.draw_networkx_nodes(
                builder.graph, pos,
                nodelist=class_nodes,
                node_color='#52BE80',
                node_size=class_size_list,
                node_shape='s',
                edgecolors='#27AE60',
                linewidths=5,
                ax=ax
            )
        
        # Draw function nodes (blue circles)
        if function_nodes:
            func_size_list = [node_sizes[n] for n in function_nodes]
            nx.draw_networkx_nodes(
                builder.graph, pos,
                nodelist=function_nodes,
                node_color='#3498DB',
                node_size=func_size_list,
                node_shape='o',
                edgecolors='#2874A6',
                linewidths=5,
                ax=ax
            )
        
        # Draw labels with BLACK text for better visibility
        for node, (x, y) in pos.items():
            # Draw white background circle/square for label readability
            node_size = node_sizes[node]
            circle_radius = (node_size / 10000) * 0.4
            
            # Main label in BLACK for maximum visibility
            ax.text(x, y, node,
                   fontsize=13,
                   fontweight='bold',
                   ha='center',
                   va='center',
                   color='black',  # Changed to BLACK
                   bbox=dict(boxstyle='round,pad=0.3', 
                           facecolor='white', 
                           edgecolor='none',
                           alpha=0.8))
            
            # Connection count below in dark gray
            in_deg = builder.graph.in_degree(node)
            out_deg = builder.graph.out_degree(node)
            
            if in_deg > 0 or out_deg > 0:
                info_text = f"↓{in_deg} ↑{out_deg}"
                ax.text(x, y - circle_radius - 0.15, info_text,
                       fontsize=10,
                       ha='center',
                       va='top',
                       color='#34495E',
                       weight='bold')
        
        # Title centered at top
        title_y = max([p[1] for p in pos.values()]) + 1.2
        
        ax.text(0, title_y, 
               "Function Call Flow Diagram",
               fontsize=26,
               fontweight='bold',
               ha='center',
               color='#2C3E50')
        
        ax.text(0, title_y - 0.4,
               "(Who Calls Who)",
               fontsize=16,
               ha='center',
               color='#7F8C8D',
               style='italic')
        
        # Legend in top-right corner
        from matplotlib.patches import Patch
        from matplotlib.lines import Line2D
        
        legend_elements = [
            Patch(facecolor='#3498DB', edgecolor='#2874A6', label='Function', linewidth=4),
            Patch(facecolor='#52BE80', edgecolor='#27AE60', label='Class', linewidth=4),
            Line2D([0], [0], color='#5D6D7E', linewidth=4, label='Single Call (→)', alpha=0.6),
            Line2D([0], [0], color='#5D6D7E', linewidth=8, label='Frequent Call (→)', alpha=0.8),
        ]
        
        legend = ax.legend(
            handles=legend_elements,
            loc='upper right',
            fontsize=12,
            framealpha=0.98,
            edgecolor='#34495E',
            facecolor='white',
            title='Legend',
            title_fontsize=14,
            borderpad=1.2,
            labelspacing=1.2
        )
        legend.get_frame().set_linewidth(3)
        
        # Info box at bottom - centered
        num_functions = len(function_nodes)
        num_classes = len(class_nodes)
        num_calls = len(builder.graph.edges())
        
        info_text = (
            f"📊 Functions: {num_functions} | Classes: {num_classes} | Calls: {num_calls}\n"
            f"💡 Arrow thickness = call frequency | ↓ = called by | ↑ = calls"
        )
        
        fig.text(
            0.5, 0.02,
            info_text,
            ha='center',
            fontsize=13,
            color='#2C3E50',
            weight='bold',
            bbox=dict(boxstyle='round,pad=1.2', 
                     facecolor='white', 
                     edgecolor='#34495E', 
                     linewidth=3)
        )
        
        # Turn off axis
        ax.axis('off')
        
        # Set equal aspect ratio for centered appearance
        ax.set_aspect('equal')
        
        # Adjust limits to center the graph
        all_x = [p[0] for p in pos.values()]
        all_y = [p[1] for p in pos.values()]
        x_margin = (max(all_x) - min(all_x)) * 0.3
        y_margin = (max(all_y) - min(all_y)) * 0.25
        
        ax.set_xlim(min(all_x) - x_margin, max(all_x) + x_margin)
        ax.set_ylim(min(all_y) - y_margin, max(all_y) + y_margin)
        
        plt.tight_layout(rect=[0, 0.03, 1, 0.97])
        
        return fig
        
    except Exception as e:
        st.error(f"❌ **Graph Building Error:** {str(e)}")
        raise Exception(f"Failed to build dependency graph: {str(e)}")