from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.aws.compute import EKS
from diagrams.aws.network import VPC
from diagrams.k8s.compute import Deploy, Job
from diagrams.k8s.storage import PV
from diagrams.onprem.ci import GithubActions
from diagrams.onprem.compute import Server
from diagrams.onprem.database import Mongodb, Mysql, Postgresql
from diagrams.onprem.gitops import ArgoCD
from diagrams.onprem.queue import Kafka, Rabbitmq
from diagrams.onprem.vcs import Github

graph_attr = {
    "fontsize": "22",
    "bgcolor": "white",
    "pad": "0.5",
    "splines": "ortho",
    "nodesep": "0.6",
    "ranksep": "1.0",
}

filename = str(Path(__file__).with_suffix(""))

with Diagram(
    "AWS Platform Architecture",
    show=False,
    direction="TB",
    graph_attr=graph_attr,
    filename=filename,
):
    with Cluster("External"):
        github = Github("GitHub")
        actions = GithubActions("GitHub-hosted\nRunners")

    with Cluster("AWS ca-central-1"):
        with Cluster("VPC"):
            with Cluster("Private Subnet"):
                with Cluster("EKS Cluster"):
                    eks = EKS("EKS Control Plane")
                    argocd = ArgoCD("ArgoCD")

                    with Cluster("CI Runners"):
                        arc = GithubActions("GitHub ARC\nRunners")

                    with Cluster("StatefulSets"):
                        rabbitmq = Rabbitmq("RabbitMQ")
                        mongodb = Mongodb("MongoDB")
                        postgres = Postgresql("PostgreSQL")
                        mysql = Mysql("MySQL")

                    with Cluster("Deployments"):
                        api_listeners = Deploy("api-listeners")
                        api_converters = Deploy("api-converters")
                        web = Deploy("web")

                    with Cluster("Jobs"):
                        mongo_migrator = Job("mongo-db-migrator")

                    with Cluster("Persistent Volumes (EBS-backed)"):
                        rabbit_pv = PV("rabbitmq-pv")
                        mongo_pv = PV("mongodb-pv")
                        postgres_pv = PV("postgresql-pv")
                        mysql_pv = PV("mysql-pv")

            with Cluster("Isolated Subnet"):
                with Cluster("Apache Kafka Cluster"):
                    kafka = Kafka("Kafka")
                    kafka_server = Server("Kafka Server")

    github >> Edge(label="push") >> actions
    github >> Edge(label="jobs") >> arc
    actions >> Edge(label="infrastructure provisioning") >> eks
    arc >> Edge(label="image / manifest update") >> argocd
    argocd >> Edge(label="sync") >> [api_listeners, api_converters, web]

    api_listeners >> Edge(label="publish") >> rabbitmq
    rabbitmq >> Edge(label="consume") >> api_converters
    api_converters >> [mongodb, postgres, mysql]
    web >> [mongodb, postgres, mysql]
    web >> Edge(label="connect") >> kafka_server
    mongo_migrator >> Edge(label="connect") >> mongodb

    rabbitmq >> rabbit_pv
    mongodb >> mongo_pv
    postgres >> postgres_pv
    mysql >> mysql_pv
