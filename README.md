<p align="center">
  <img src="https://github.com/intel/optimization-zone/blob/main/images/logo-classicblue-800px.png?raw=true" alt="Intel Logo" width="250"/>
</p>

# Intel Optimization Zone - Intel Tuning Guides

This repository contains a collection of Intel tuning guides and Intel optimization recipes specifically designed for Software, Workloads, Performance Analysis, Monitoring Tools, and Hardware optimal configurations. Our comprehensive resources include detailed configuration recommendations, performance tuning techniques, and best practices to help you unlock the full potential of your Intel Architecture.

### 🤖 Using these guides with AI agents

Install the router skill as a Claude Code plugin. It finds the matching guide for your task and loads only that guide:

```
/plugin marketplace add intel/optimization-zone
/plugin install optimization-zone@intel-optimization-zone
```

Other agents can use the skill in [`skills/xeon-tuning/`](skills/xeon-tuning/SKILL.md) or the index in [`llms.txt`](llms.txt). Guidance for agents working in this repo is in [`AGENTS.md`](AGENTS.md).

## What You'll Find Here

### 💻 Software Tuning Guides

Comprehensive optimization tuning guides for various software including databases (i.e. Cassandra, MySQL, PostgreSQL), data processing frameworks (i.e. Spark, Gluten), container orchestration (Kubernetes), and programming languages (i.e. Java), covering configuration tuning, memory management, and best practices for Intel architectures.

### 🔧 Workloads & Benchmarks

Industry-standard benchmark configurations and execution guides including enabling you to measure, validate, and compare your optimization results against established performance baselines.

### 📊 Performance Analysis & Monitoring Tools

Detailed guides for leveraging performance analysis and monitoring tools to identify bottlenecks, analyze system behavior, and optimize your workloads on Intel hardware.

### ⚙️ Intel Hardware Optimal Configurations

Best practices and configuration recommendations for getting the most out of your Intel architecture, including BIOS settings, CPU tuning, memory optimization, and system-level configurations to efficiency and performance.

### 🚀 Goal

We aim to provide a dynamic resource where users can find the latest optimization strategies, contribute feedback, and report issues.

## Table of Contents

- Software
  - [Common Recommendations](software/common/README.md)
  - [Cassandra](software/cassandra/README.md)
      - [Cassandra QAT](software/cassandra/QAT/README.md)
  - [Envoy](software/envoy/README.md)
  - [Gluten](software/gluten/README.md)
  - [Java](software/java/README.md)
  - [Kafka](software/kafka/README.md)
  - [Kubernetes](software/kubernetes/README.md)
    - [NRI Resource-Policy Plugins](software/kubernetes/nri-resource-policies/README.md)
  - [Microsoft SQL Server (MSSQL)](software/mssql/README.md)
  - [MySQL & PostgreSQL](software/mysql-postgresql/README.md)
  - [NGINX](software/nginx/README.md)
      - [NGINX QAT](software/nginx/QAT/README.md)
  - [NumPy](software/numpy/README.md)
  - [R (Rlang / Rstats)](software/R/README.md)
  - [scikit-learn](software/scikit-learn/README.md)
  - [Similarity Search](software/similarity-search/README.md)
    - [LanceDB](software/similarity-search/lanceDB/README.md)
    - [Redis](software/similarity-search/redis/README.md)
  - [Spark](software/spark/README.md)
  - [TensorFlow](software/tensorflow/)
    - [BERT – NLP](software/tensorflow/nlp-transformers-bert/README.md)
    - [ResNet50 – Computer Vision](software/tensorflow/computer-vision-resnet50/README.md)
    - [RGAT – Graph Neural Networks](software/tensorflow/graph-neural-networks-rgat/README.md)
  - [vLLM](software/vllm/README.md)
  - [XGBoost](software/xgboost/README.md)
  - [zlib-accel](software/zlib-accel/README.md)
  - [zstd](software/zstd/README.md)
- Workloads
  - [Cassandra Stress](workloads/cassandra-stress/README.md)
  - [HPC](workloads/hpc/README.md)
  - [TPC-DS](workloads/tpc-ds/README.md)
  - [TPC-H](workloads/tpc-h/README.md)
- [Performance Analysis and Monitoring Tools](tools/README.md "A summary of the tools included in this directory")
  - [gProfiler](tools/gprofiler/README.md)
  - [PCM](tools/pcm/README.md)
  - [PerfSpect](tools/perfspect/README.md)
  - [VTune Profiler](tools/vtune/README.md)
- Hardware
  - [Hardware Prefetch Controls for Intel(R) E-Cores](hardware/HWPrefetchTuning/README.md)
  - [NUMA](hardware/NUMA/README.md)
    - [Case Studies](hardware/NUMA/case_studies/README.md)
      - [Java Server-Side Workload Performance](hardware/NUMA/case_studies/java_server_side_workload.md)
    - [Cloud Instances](hardware/NUMA/cloud_instances/README.md)
      - [GNR (8i) on AWS](hardware/NUMA/cloud_instances/aws_gnr.md)
      - [GNR (C4) on GCP](hardware/NUMA/cloud_instances/gcp_gnr.md)
      - [Cross-Cloud Comparison](hardware/NUMA/cloud_instances/cross_cloud.md)
  - [PMU](hardware/PMU/README.md)
  - [Priority Core Turbo](hardware/priority_core_turbo/README.md)
  - [Scaling](hardware/scaling/README.md)

## Contributing

We welcome community contributions to this project. Whether you are an Intel
hardware enthusiast, a software developer, or a performance engineer, your
input is valuable to us. Here are some ways you can contribute:

1. Open Pull Requests: If you have optimization recipes, tuning guides, or any
other relevant content for Intel Hardware, feel free to open a pull request.
Our maintainers, who are Intel engineers with expertise in specific areas, will
review and approve your contributions.

2. Report Issues/Make Suggestions: If you encounter any issues or bugs, or if
you have suggestions for additional materials, or missing any favorite
workloads or software recipes please report them through GitHub issues.

3. Review and Feedback: You can also contribute by reviewing existing content
and providing feedback. This helps us maintain high-quality documentation and
ensures that the information remains up-to-date and relevant.

## License

Unless otherwise stated, documentation in this repository is licensed under
the [Creative Commons Attribution 4.0 International (CC BY 4.0) license](LICENSES/CC-BY-4.0.txt)
and source code snippets included in the documentation are licensed under
the [MIT license](/LICENSES/MIT.txt).

Please check individual files for any exceptions or additional terms.

## Disclaimer

Performance varies by use, configuration and other factors. Learn more on the [Performance Index site](https://edc.intel.com/content/www/us/en/products/performance/benchmarks/overview/). Performance results are based on testing as of dates shown in configurations and may not reflect all publicly available updates. No product or component can be absolutely secure. Your costs and results may vary. Intel technologies may require enabled hardware, software or service activation. See our complete [Legal Notices and Disclaimers](https://www.intel.com/LegalNoticesAndDisclaimers).

© Intel Corporation.  Intel, the Intel logo, and other Intel marks are trademarks of Intel Corporation or its subsidiaries.  Other names and brands may be claimed as the property of others.
