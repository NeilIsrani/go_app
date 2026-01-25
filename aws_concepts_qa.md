# AWS Deployment - Key Questions & Answers

## 1. What is a Virtual Machine? How is running a program on a VM different from running it locally?

### Virtual Machine (VM):
A **Virtual Machine** is a software emulation of a physical computer. It runs an operating system and applications just like a physical machine, but it's hosted on shared physical hardware managed by a cloud provider.

### Differences: Running on VM vs. Locally

| Aspect | Local Machine | Virtual Machine (EC2) |
|--------|--------------|----------------------|
| **Hardware** | Your physical computer | AWS's physical servers |
| **Resources** | Limited by your machine | Scalable, pay for what you use |
| **Access** | Only from your machine | Accessible from anywhere (with proper security) |
| **Setup** | Install dependencies locally | Configure remote environment |
| **Network** | Localhost (127.0.0.1) | Public IP address |
| **Deployment** | Run directly | Upload binary, configure security |
| **Cost** | One-time hardware cost | Pay-per-use model |
| **Maintenance** | You maintain hardware | AWS maintains infrastructure |

### Our Experience:
- **Local**: Compiled and tested Go code on Mac
- **VM**: Cross-compiled for Linux, uploaded to EC2, runs remotely
- **Key Difference**: VM is accessible to anyone on the internet (with proper security), local is only accessible on your network

---

## 2. What do you need to do if your IP address changes?

### The Problem:
When you SSH into EC2, you likely configured the security group to allow SSH (port 22) from "My IP". If your IP address changes, you'll be locked out.

### Solutions:

**Option 1: Update Security Group Rule**
- Go to AWS Console → EC2 → Security Groups
- Edit inbound rules for port 22
- Update the source IP to your new IP address
- Save changes

**Option 2: Use IP Range (Less Secure)**
- Allow a range of IPs (e.g., `73.17.207.0/24`)
- Covers multiple IPs from your ISP
- Less secure but more flexible

**Option 3: Use VPN or Static IP**
- Use a VPN service with static IP
- Or get a static IP from your ISP
- More reliable but may have costs

**Option 4: Allow from Anywhere (NOT Recommended)**
- Set source to `0.0.0.0/0` for port 22
- **Security Risk**: Anyone can attempt SSH access
- Only for testing, never for production

### Best Practice:
- Use "My IP" for SSH (port 22) - most secure
- Use `0.0.0.0/0` for web service (port 8080) - if you want public access
- Regularly update security group rules as needed

---

## 3. Elastic IP Address - What is it and why use it?

### The Problem:
Every time you stop, restart, or terminate an EC2 instance, AWS assigns a **new public IP address**. This means:
- Your IP changes: `54.245.162.100` → different IP after restart
- Need to update security groups
- Need to update DNS records
- Need to update any hardcoded IPs in code/config

### Elastic IP Solution:
An **Elastic IP** is a static, public IPv4 address that you can:
- Allocate to your AWS account
- Associate with your EC2 instance
- Keep even if instance stops/restarts
- Reassociate to different instances

### Cost:
- **Free** when attached to a running instance
- **Charged** when allocated but not attached to a running instance
- **Charged** for additional Elastic IPs beyond the first one per instance

### When to Use:
- ✅ Need consistent IP for DNS records
- ✅ Need IP for SSL certificates
- ✅ Running production services
- ✅ Need to easily swap instances

### When NOT to Use:
- ❌ Just for testing/learning
- ❌ Don't need consistent IP
- ❌ Cost-sensitive development

### Our Case:
- We used dynamic IP: `54.245.162.100`
- Works fine for testing
- For production, Elastic IP would be better

---

## 4. Instance Types - What level of service are you "paying" for?

### Our Instance: t3.micro

| Specification | Value | What It Means |
|--------------|-------|---------------|
| **vCPUs** | 2 | Virtual processors available |
| **RAM** | 1 GB | Memory for running applications |
| **Network** | Up to 5 Gbps | Network bandwidth |
| **Storage** | EBS only | Uses Elastic Block Store |
| **Burstable** | Yes | Can burst above baseline |

### Instance Type Categories:

**General Purpose (t3.micro):**
- Balanced compute, memory, networking
- Good for: Web servers, small applications
- **Cost**: Very low (often free tier eligible)

**Compute Optimized (c5, c6):**
- High-performance processors
- Good for: CPU-intensive tasks, batch processing
- **Cost**: Higher

**Memory Optimized (r5, r6):**
- High memory-to-CPU ratio
- Good for: Databases, in-memory caching
- **Cost**: Higher

**Storage Optimized (i3, d2):**
- High IOPS, local SSD storage
- Good for: Databases, data warehousing
- **Cost**: Higher

### Why It Matters:
- **Performance**: More resources = faster processing
- **Cost**: Larger instances cost more
- **Right-sizing**: Match instance to workload
- **Scaling**: Can upgrade/downgrade as needed

### Our t3.micro:
- **Suitable for**: Learning, small applications, low traffic
- **Limitations**: Limited RAM, burstable performance
- **Cost**: Free tier eligible (750 hours/month)
- **For Production**: May need larger instance for real traffic

---

## 5. AWS vs. GCP - What was different?

### Setup Complexity:

**AWS:**
- Manual security group configuration
- SSH key management and file permissions
- Manual binary upload via `scp`
- Cross-compilation required (GOOS/GOARCH)
- More infrastructure knowledge needed
- More granular control

**GCP:**
- More automated deployment options
- Better integration with development tools
- Simpler initial setup (Cloud Run, App Engine)
- Less direct VM management
- More abstraction layers

### Key Differences:

| Aspect | AWS | GCP |
|--------|-----|-----|
| **Learning Curve** | Steeper | Gentler |
| **Control** | More granular | More abstracted |
| **Documentation** | Extensive but complex | Clear and beginner-friendly |
| **Services** | More services, more options | Focused, well-integrated |
| **Market Share** | Larger | Growing |
| **Pricing** | Complex pricing | Simpler pricing model |

### Our Experience:
- **AWS**: More manual steps, more to learn, more control
- **GCP**: Easier to get started, less infrastructure management
- **Both**: Powerful platforms, different philosophies

---

## 6. What testing did you do, and how?

### Testing Methods:

**1. Manual Testing:**
```bash
# Test from local machine
curl -v http://54.245.162.100:8080/albums

# Test from EC2
curl localhost:8080/albums
```
- **Purpose**: Verify basic functionality
- **What we tested**: GET /albums endpoint
- **Result**: Confirmed server responds correctly

**2. Load Testing:**
- **Tool**: Python script with `requests` library
- **Duration**: 30 seconds
- **Method**: Sequential GET requests
- **Metrics Collected**:
  - Response time per request
  - Total requests
  - Average, median, percentiles
  - Max response time

**3. Performance Analysis:**
- **Visualization**: Histogram and scatter plot
- **Statistics**: Mean, median, 95th/99th percentiles
- **Insights**: Long tail distribution, variability

### Expected Findings:
- **Long Tail**: Most requests fast, some outliers slow
- **Network Latency**: Geographic distance affects response times
- **Instance Limits**: t3.micro has resource constraints
- **Variability**: Response times not perfectly consistent

### Testing Tools Used:
- `curl`: Command-line HTTP client
- Python `requests`: HTTP library for load testing
- `matplotlib`: Visualization of results
- `numpy`: Statistical analysis

---

## Summary: Key Learnings

1. **VMs provide isolated, scalable computing** - different from local execution
2. **Security requires multiple layers** - SSH keys + security groups
3. **IP management matters** - Elastic IP for production, dynamic IP for testing
4. **Instance types determine performance** - right-sizing is crucial
5. **AWS offers control but complexity** - trade-off between control and ease
6. **Testing reveals real-world behavior** - load testing shows actual performance

---

## Next Steps for Production:

- [ ] Use Elastic IP for consistent addressing
- [ ] Set up proper monitoring and logging
- [ ] Configure auto-scaling for traffic spikes
- [ ] Implement load balancing for high availability
- [ ] Set up CI/CD pipeline for deployments
- [ ] Use proper secrets management
- [ ] Implement health checks and monitoring
