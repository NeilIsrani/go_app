# AWS Deployment & Cloud Concepts
## From Local Development to Cloud Deployment

---

## Slide 1: What is a Virtual Machine (VM)?

### Key Concepts:
- **Virtual Machine**: A software emulation of a physical computer
- Runs an operating system (Amazon Linux 2023 in our case)
- Hosted on physical hardware managed by AWS
- Provides isolated computing environment

### Running on VM vs. Locally:
- **Local**: Runs on your physical machine, uses your resources
- **VM**: Runs on remote server, uses cloud provider's resources
- **Benefits**: Scalability, accessibility, isolation, cost-effective
- **Trade-offs**: Network latency, setup complexity, dependency on internet

### Our Experience:
- Compiled Go binary locally (`newmain`)
- Uploaded to EC2 VM via `scp`
- Server runs remotely, accessible from anywhere

---

## Slide 2: SSH & Security Groups

### SSH (Secure Shell):
- **Purpose**: Secure remote access to EC2 instance
- **Authentication**: Uses PEM key file (private key)
- **Connection**: `ssh -i key.pem ec2-user@IP_ADDRESS`
- **Security**: Key file must have restricted permissions (`chmod 400`)

### Security Groups:
- **What**: Virtual firewall controlling inbound/outbound traffic
- **Our Setup**: 
  - Port 22 (SSH) - for remote access
  - Port 8080 (HTTP) - for web service
- **IP Address Changes**: 
  - If your IP changes, update security group rules
  - Options: Use "My IP" (requires updates) or specific IP range
  - Elastic IP can help with EC2 IP changes (at a cost)

### Key Learning:
- Security is multi-layered (SSH keys + security groups)
- Network access must be explicitly allowed

---

## Slide 3: EC2 Instance Types & Elastic IP

### Instance Types (t3.micro in our case):
- **t3.micro**: 
  - 2 vCPUs, 1 GB RAM
  - Burstable performance
  - Free tier eligible
- **Why it matters**:
  - Determines compute power, memory, network performance
  - Affects cost and application performance
  - Right-sizing is crucial for cost optimization

### Elastic IP Address:
- **Problem**: EC2 gets new IP when restarted/stopped
- **Elastic IP**: Static IP address you own
- **Cost**: Free when attached to running instance
- **Use Case**: When you need consistent IP for DNS, SSL certificates

### Our Experience:
- Used dynamic public IP: `54.245.162.100`
- IP changes on restart - need to update security groups
- For production, Elastic IP would be better

---

## Slide 4: AWS vs. GCP Comparison

### AWS (What we just did):
- **Setup Complexity**: High
  - Manual security group configuration
  - SSH key management
  - Manual binary upload via `scp`
  - Cross-compilation required
- **Control**: Full control over VM
- **Learning Curve**: Steeper, more infrastructure knowledge needed

### GCP (Previous experience):
- **Setup Complexity**: Lower
  - More automated deployment options
  - Better integration with development tools
  - Simpler initial setup
- **Control**: More abstraction, less direct VM access
- **Learning Curve**: Gentler for beginners

### Key Differences:
- **AWS**: More granular control, more manual steps
- **GCP**: More automation, higher-level abstractions
- **Both**: Powerful cloud platforms, different philosophies

---

## Slide 5: Testing & Performance Insights

### Testing Methods:
1. **Manual Testing**: `curl http://IP:8080/albums`
2. **Load Testing**: Python script with `requests` library
3. **Performance Metrics**: Response times, percentiles

### Load Testing Results (Expected):
- **Long Tail Distribution**: Most requests fast, some slow
- **Percentiles**: 
  - Median (50th): Typical response time
  - 95th/99th: Outlier performance
  - Large gap = high variability
- **Factors Affecting Performance**:
  - Network latency (local → EC2)
  - Server processing time
  - EC2 instance resources (t3.micro limitations)
  - Concurrent load

### Key Insights:
- **Infrastructure matters**: Instance type affects performance
- **Network latency**: Geographic distance impacts response times
- **Scalability**: Single instance has limits; need load balancing for scale
- **Monitoring**: Essential to understand real-world performance

---

## Summary: Key Takeaways

1. **VMs provide isolated, scalable computing environments**
2. **Security requires multiple layers (SSH, security groups)**
3. **Instance types determine performance and cost**
4. **AWS offers control but requires more setup**
5. **Performance testing reveals real-world behavior**

---

## Questions for Further Exploration

- How would you handle 1000 concurrent users?
- What happens if the EC2 instance fails?
- How do you monitor and log production services?
- What's the difference between containers and VMs?
