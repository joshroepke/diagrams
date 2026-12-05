from diagrams import Cluster, Diagram, Edge
from diagrams.aws.compute import EKS
from diagrams.aws.network import ALB, InternetGateway, NATGateway, VPC
from diagrams.aws.storage import EBS
from diagrams.k8s.compute import Deploy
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

with Diagram(
    "AWS Platform Architecture",
    show=False,
    direction="TB",
    graph_attr=graph_attr,
    filename="aws_platform",
):
    with Cluster("External"):
        github = Github("GitHub")
        actions = GithubActions("GitHub-hosted\nRunners")

    with Cluster("AWS ca-central-1"):
        with Cluster("VPC"):
            igw = InternetGateway("Internet Gateway")

            with Cluster("Public Subnet"):
                nat = NATGateway("NAT Gateway")
                alb = ALB("Application Load Balancer")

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
                        listeners = Deploy("listeners")
                        converters = Deploy("converters")
                        api = Deploy("api")

            with Cluster("Isolated Subnet"):
                with Cluster("Apache Kafka Cluster"):
                    kafka = Kafka("Kafka")
                    kafka_server = Server("Kafka Server")

                with Cluster("EBS Volumes"):
                    rabbit_ebs = EBS("RabbitMQ")
                    mongo_ebs = EBS("MongoDB")
                    postgres_ebs = EBS("PostgreSQL")
                    mysql_ebs = EBS("MySQL")

    github >> Edge(label="push") >> actions
    github >> Edge(label="jobs") >> arc
    actions >> Edge(label="infrastructure provisioning") >> igw
    alb >> Edge(style="invis") >> arc
    arc >> Edge(label="image / manifest update") >> argocd
    argocd >> Edge(label="sync") >> [listeners, converters, api]

    igw >> Edge(label="ingress") >> alb
    alb >> Edge(label="ingress") >> api
    nat >> Edge(label="egress") >> igw

    listeners >> Edge(label="publish") >> rabbitmq
    rabbitmq >> Edge(label="consume") >> converters
    converters >> [mongodb, postgres, mysql]
    api >> [mongodb, postgres, mysql]
    api >> Edge(label="connect") >> kafka_server

    rabbitmq >> rabbit_ebs
    mongodb >> mongo_ebs
    postgres >> postgres_ebs
    mysql >> mysql_ebs
